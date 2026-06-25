"""Tests for phenotype loading."""

import pytest

from open_phenotypes.loader import list_phenotypes, load_phenotype


def test_list_phenotypes_includes_bundled_definitions() -> None:
    ids = list_phenotypes()
    assert "atrial_fibrillation" in ids
    assert "endoscopic_hemostasis" in ids
    assert "doac_exposure" in ids
    assert "composite_thromboembolism" in ids


def test_load_atrial_fibrillation() -> None:
    phenotype = load_phenotype("atrial_fibrillation")
    assert phenotype.name == "Atrial Fibrillation"
    assert len(phenotype.codes["icd10_cm"]) == 7
    assert len(phenotype.rules) == 2


def test_load_endoscopic_hemostasis() -> None:
    phenotype = load_phenotype("endoscopic_hemostasis")
    assert phenotype.name == "Endoscopic Hemostasis for GI Bleeding"
    assert len(phenotype.codes["cpt"]) == 8
    assert phenotype.code_values("cpt")[:6] == [
        "43255",
        "43244",
        "43227",
        "43243",
        "45382",
        "45385",
    ]
    assert any(rule.type == "first_occurrence" for rule in phenotype.rules)


def test_load_doac_exposure() -> None:
    phenotype = load_phenotype("doac_exposure")
    assert phenotype.name == "DOAC or Warfarin Anticoagulation Exposure"
    assert len(phenotype.codes["rxnorm"]) == 5
    assert "1364430" in phenotype.code_values("rxnorm")
    assert "11289" in phenotype.code_values("rxnorm")

    rule_types = {rule.type for rule in phenotype.rules}
    assert "days_before_index" in rule_types
    assert "days_after_index" in rule_types
    assert "must_not_have" in rule_types

    early = next(r for r in phenotype.rules if r.id == "early_cohort_window")
    delayed = next(r for r in phenotype.rules if r.id == "delayed_cohort_window")
    assert early.value == "0:7"
    assert delayed.value == "8:30"


def test_load_composite_thromboembolism() -> None:
    phenotype = load_phenotype("composite_thromboembolism")
    assert phenotype.name == "Composite Thromboembolic Event"
    assert len(phenotype.codes["icd10_cm"]) == 22
    assert "I63.9" in phenotype.code_values("icd10_cm")
    assert "I26.90" in phenotype.code_values("icd10_cm")
    assert "I74.2" in phenotype.code_values("icd10_cm")

    primary = next(r for r in phenotype.rules if r.id == "primary_follow_up_window")
    assert primary.value == "7:97"
    assert any(r.id == "inpatient_confirmation" for r in phenotype.rules)


def test_load_missing_phenotype_raises() -> None:
    with pytest.raises(FileNotFoundError, match="not found"):
        load_phenotype("does_not_exist")
