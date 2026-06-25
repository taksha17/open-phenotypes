"""Tests for CLI."""

import json
import subprocess
import sys


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "open_phenotypes.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_list() -> None:
    result = run_cli("list")
    assert result.returncode == 0
    assert "atrial_fibrillation" in result.stdout


def test_cli_explain() -> None:
    result = run_cli("explain", "atrial_fibrillation")
    assert result.returncode == 0
    assert "Atrial Fibrillation" in result.stdout
    assert "I48.0" in result.stdout


def test_cli_validate() -> None:
    result = run_cli("validate", "atrial_fibrillation")
    assert result.returncode == 0
    assert "valid" in result.stdout.lower()


def test_cli_codes_json() -> None:
    result = run_cli("codes", "atrial_fibrillation", "--json")
    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert "icd10_cm" in payload
    assert "I48.91" in payload["icd10_cm"]


def test_cli_study_explain() -> None:
    result = run_cli("study", "explain", "gi_doac_resumption")
    assert result.returncode == 0
    assert "gi_doac_resumption" in result.stdout or "DOAC Resumption" in result.stdout
    assert "atrial_fibrillation" in result.stdout
    assert "composite_thromboembolism" in result.stdout
