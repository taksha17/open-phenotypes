"""Command-line interface for open-phenotypes."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from open_phenotypes import __version__
from open_phenotypes.loader import list_phenotypes, load_phenotype, load_phenotype_file
from open_phenotypes.study_loader import list_studies, load_study, resolve_study_phenotypes
from open_phenotypes.validator import validate_phenotype, validate_phenotype_data


def _cmd_list(_: argparse.Namespace) -> int:
    for phenotype_id in list_phenotypes():
        phenotype = load_phenotype(phenotype_id)
        print(f"{phenotype_id:30} {phenotype.name} (v{phenotype.version})")
    return 0


def _cmd_explain(args: argparse.Namespace) -> int:
    phenotype = load_phenotype(args.phenotype_id)
    print(f"# {phenotype.name}")
    print(f"ID: {phenotype.id}  |  Version: {phenotype.version}\n")
    print("## What is this clinically?")
    print(phenotype.clinical_summary.strip())
    print("\n## Study use")
    print(phenotype.description.strip())
    if phenotype.rules:
        print("\n## Rules")
        for rule in phenotype.rules:
            print(f"- [{rule.type}] {rule.description} (value: {rule.value})")
    print("\n## Codes")
    for system, entries in phenotype.codes.items():
        print(f"\n### {system}")
        for entry in entries:
            print(f"  {entry.code:12} {entry.description}")
    if phenotype.references:
        print("\n## References")
        for ref in phenotype.references:
            suffix = f" — {ref.section}" if ref.section else ""
            print(f"- {ref.source}{suffix}")
    return 0


def _cmd_codes(args: argparse.Namespace) -> int:
    phenotype = load_phenotype(args.phenotype_id)
    if args.json:
        payload = {system: [entry.code for entry in entries] for system, entries in phenotype.codes.items()}
        print(json.dumps(payload, indent=2))
        return 0

    for system, entries in phenotype.codes.items():
        for entry in entries:
            print(f"{system}\t{entry.code}\t{entry.description}")
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    if args.file:
        path = Path(args.file)
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        report = validate_phenotype_data(raw)
        phenotype_name = raw.get("id", path.stem) if isinstance(raw, dict) else path.stem
    else:
        phenotype = load_phenotype(args.phenotype_id)
        report = validate_phenotype(phenotype)
        phenotype_name = phenotype.id

    print(f"Validating: {phenotype_name}")
    print(report.summary())
    return 0 if report.valid else 1


def _cmd_study_list(_: argparse.Namespace) -> int:
    for study_id in list_studies():
        study = load_study(study_id)
        print(f"{study_id:30} {study.name} (v{study.version})")
    return 0


def _cmd_study_explain(args: argparse.Namespace) -> int:
    study = load_study(args.study_id)
    print(f"# {study.name}")
    print(f"ID: {study.id}  |  Version: {study.version}\n")
    print(study.description.strip())

    if study.reference:
        print("\n## Reference")
        print(study.reference.title)
        if study.reference.document:
            print(f"Document: {study.reference.document}")

    if study.design:
        print("\n## Design")
        print(f"- Type: {study.design.type}")
        if study.design.platform:
            print(f"- Platform: {study.design.platform}")
        if study.design.assignment:
            print(f"- Assignment: {study.design.assignment}")
        if study.design.landmark_day is not None:
            print(f"- Landmark day: {study.design.landmark_day}")
        if study.design.study_period:
            print(f"- Study period: {study.design.study_period}")

    print("\n## Phenotype pipeline")
    phenotypes = resolve_study_phenotypes(study)
    for index, link in enumerate(study.phenotypes, start=1):
        phenotype = phenotypes[link.id]
        print(f"\n{index}. [{link.role}] {link.label}")
        print(f"   → {link.id} (v{phenotype.version})")
        systems = ", ".join(phenotype.codes.keys())
        print(f"   Codes: {systems}")

    print("\n## Next steps")
    print("- Team brief: docs/TEAM_METHODS_SUMMARY.md")
    print(f"- Phenotype detail: open-phenotypes explain <phenotype_id>")
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="open-phenotypes",
        description="Open clinical phenotype definitions for observational EHR research",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List bundled phenotypes").set_defaults(func=_cmd_list)

    explain = sub.add_parser("explain", help="Plain-language summary of a phenotype")
    explain.add_argument("phenotype_id", help="Phenotype id (e.g. atrial_fibrillation)")
    explain.set_defaults(func=_cmd_explain)

    codes = sub.add_parser("codes", help="Export code lists")
    codes.add_argument("phenotype_id")
    codes.add_argument("--json", action="store_true", help="Output as JSON")
    codes.set_defaults(func=_cmd_codes)

    validate = sub.add_parser("validate", help="Validate a phenotype definition")
    validate.add_argument("phenotype_id", nargs="?", help="Bundled phenotype id")
    validate.add_argument("--file", "-f", help="Path to a custom YAML phenotype file")
    validate.set_defaults(func=_cmd_validate)

    study = sub.add_parser("study", help="Study protocols linking phenotypes")
    study_sub = study.add_subparsers(dest="study_command", required=True)

    study_sub.add_parser("list", help="List bundled study protocols").set_defaults(
        func=_cmd_study_list
    )

    study_explain = study_sub.add_parser("explain", help="Explain a full study pipeline")
    study_explain.add_argument("study_id", help="Study id (e.g. gi_doac_resumption)")
    study_explain.set_defaults(func=_cmd_study_explain)

    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    if args.command == "validate" and not args.file and not args.phenotype_id:
        parser.error("validate requires phenotype_id or --file")
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
