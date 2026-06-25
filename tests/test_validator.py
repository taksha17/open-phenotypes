"""Tests for phenotype validation."""

from open_phenotypes.loader import load_phenotype
from open_phenotypes.validator import validate_phenotype, validate_phenotype_data


def test_bundled_af_is_valid() -> None:
    phenotype = load_phenotype("atrial_fibrillation")
    report = validate_phenotype(phenotype)
    assert report.valid
    assert not report.errors


def test_bundled_endoscopic_hemostasis_is_valid() -> None:
    phenotype = load_phenotype("endoscopic_hemostasis")
    report = validate_phenotype(phenotype)
    assert report.valid
    assert not report.errors


def test_bundled_doac_exposure_is_valid() -> None:
    phenotype = load_phenotype("doac_exposure")
    report = validate_phenotype(phenotype)
    assert report.valid
    assert not report.errors


def test_bundled_composite_thromboembolism_is_valid() -> None:
    phenotype = load_phenotype("composite_thromboembolism")
    report = validate_phenotype(phenotype)
    assert report.valid
    assert not report.errors


def test_invalid_schema_rejected() -> None:
    report = validate_phenotype_data({"id": "bad", "name": "Missing fields"})
    assert not report.valid
    assert report.errors


def test_duplicate_codes_flagged() -> None:
    phenotype = load_phenotype("atrial_fibrillation")
    data = phenotype.model_dump()
    data["codes"]["icd10_cm"].append(data["codes"]["icd10_cm"][0])
    report = validate_phenotype_data(data)
    assert not report.valid
    assert any("Duplicate" in error for error in report.errors)
