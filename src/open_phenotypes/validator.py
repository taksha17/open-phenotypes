"""Validate phenotype definitions and produce structured reports."""

from pydantic import ValidationError

from open_phenotypes.models import Phenotype


class ValidationReport:
    def __init__(self, valid: bool, errors: list[str], warnings: list[str] | None = None) -> None:
        self.valid = valid
        self.errors = errors
        self.warnings = warnings or []

    def summary(self) -> str:
        if self.valid:
            lines = ["Phenotype definition is valid."]
            if self.warnings:
                lines.append(f"Warnings ({len(self.warnings)}):")
                lines.extend(f"  - {warning}" for warning in self.warnings)
            return "\n".join(lines)

        lines = [f"Validation failed with {len(self.errors)} error(s):"]
        lines.extend(f"  - {error}" for error in self.errors)
        if self.warnings:
            lines.append(f"Warnings ({len(self.warnings)}):")
            lines.extend(f"  - {warning}" for warning in self.warnings)
        return "\n".join(lines)


def validate_phenotype(phenotype: Phenotype) -> ValidationReport:
    """Run semantic checks beyond basic schema validation."""
    errors: list[str] = []
    warnings: list[str] = []

    seen: set[tuple[str, str]] = set()
    for system, entry in phenotype.all_codes():
        key = (system, entry.code.upper())
        if key in seen:
            errors.append(f"Duplicate code '{entry.code}' in system '{system}'")
        seen.add(key)

    for system, entries in phenotype.codes.items():
        for entry in entries:
            if system == "icd10_cm" and not entry.code[0].isalpha():
                warnings.append(f"ICD-10-CM code '{entry.code}' usually starts with a letter")
            if system == "loinc" and not entry.code.isdigit():
                warnings.append(f"LOINC code '{entry.code}' is typically numeric")

    if not phenotype.references:
        warnings.append("No source references documented — add one for reproducibility")

    return ValidationReport(valid=len(errors) == 0, errors=errors, warnings=warnings)


def validate_phenotype_data(raw: dict) -> ValidationReport:
    """Validate raw YAML content before it becomes a Phenotype."""
    try:
        phenotype = Phenotype.model_validate(raw)
    except ValidationError as exc:
        return ValidationReport(
            valid=False,
            errors=[f"{'.'.join(str(part) for part in err['loc'])}: {err['msg']}" for err in exc.errors()],
        )
    return validate_phenotype(phenotype)
