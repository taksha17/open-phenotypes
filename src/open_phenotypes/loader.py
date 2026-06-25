"""Load phenotype definitions from YAML files."""

from __future__ import annotations

from importlib import resources
from pathlib import Path

import yaml

from open_phenotypes.models import Phenotype


def _phenotypes_dir() -> Path:
    return Path(str(resources.files("open_phenotypes.phenotypes")))


def list_phenotypes() -> list[str]:
    """Return ids of bundled phenotype definitions."""
    directory = _phenotypes_dir()
    return sorted(path.stem for path in directory.glob("*.yaml"))


def load_phenotype(phenotype_id: str, *, path: Path | None = None) -> Phenotype:
    """Load a phenotype by id from the bundled library or an explicit file path."""
    file_path = path or (_phenotypes_dir() / f"{phenotype_id}.yaml")
    if not file_path.exists():
        available = ", ".join(list_phenotypes()) or "(none)"
        raise FileNotFoundError(
            f"Phenotype '{phenotype_id}' not found at {file_path}. Available: {available}"
        )

    raw = yaml.safe_load(file_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"Invalid phenotype file (expected mapping): {file_path}")

    phenotype = Phenotype.model_validate(raw)
    if path is None and phenotype.id != phenotype_id:
        raise ValueError(
            f"Phenotype id '{phenotype.id}' does not match filename '{phenotype_id}'"
        )
    return phenotype


def load_phenotype_file(path: Path) -> Phenotype:
    """Load a phenotype from any YAML file path."""
    return load_phenotype(path.stem, path=path)
