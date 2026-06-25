"""Load study protocol definitions."""

from __future__ import annotations

from importlib import resources
from pathlib import Path

import yaml

from open_phenotypes.loader import list_phenotypes, load_phenotype
from open_phenotypes.study_models import Study


def _studies_dir() -> Path:
    return Path(str(resources.files("open_phenotypes.studies")))


def list_studies() -> list[str]:
    directory = _studies_dir()
    return sorted(path.stem for path in directory.glob("*.yaml"))


def load_study(study_id: str, *, path: Path | None = None) -> Study:
    file_path = path or (_studies_dir() / f"{study_id}.yaml")
    if not file_path.exists():
        available = ", ".join(list_studies()) or "(none)"
        raise FileNotFoundError(
            f"Study '{study_id}' not found at {file_path}. Available: {available}"
        )

    raw = yaml.safe_load(file_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"Invalid study file (expected mapping): {file_path}")

    study = Study.model_validate(raw)
    if path is None and study.id != study_id:
        raise ValueError(f"Study id '{study.id}' does not match filename '{study_id}'")

    available = set(list_phenotypes())
    missing = [link.id for link in study.phenotypes if link.id not in available]
    if missing:
        raise ValueError(
            f"Study '{study.id}' references unknown phenotype(s): {', '.join(missing)}"
        )

    return study


def resolve_study_phenotypes(study: Study):
    """Load all phenotypes referenced by a study."""
    return {link.id: load_phenotype(link.id) for link in study.phenotypes}
