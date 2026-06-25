"""Tests for study protocol loading."""

import pytest

from open_phenotypes.study_loader import list_studies, load_study, resolve_study_phenotypes


def test_list_studies_includes_gi_protocol() -> None:
    assert "gi_doac_resumption" in list_studies()


def test_load_gi_doac_resumption_study() -> None:
    study = load_study("gi_doac_resumption")
    assert study.design is not None
    assert study.design.landmark_day == 7
    assert len(study.phenotypes) == 4

    roles = [link.role for link in study.phenotypes]
    assert roles == ["eligibility", "index_event", "exposure", "primary_outcome"]


def test_resolve_study_phenotypes() -> None:
    study = load_study("gi_doac_resumption")
    phenotypes = resolve_study_phenotypes(study)
    assert set(phenotypes) == {
        "atrial_fibrillation",
        "endoscopic_hemostasis",
        "doac_exposure",
        "composite_thromboembolism",
    }


def test_load_missing_study_raises() -> None:
    with pytest.raises(FileNotFoundError, match="not found"):
        load_study("does_not_exist")
