"""Pydantic models for phenotype YAML definitions."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

CodeSystem = Literal["icd10_cm", "cpt", "rxnorm", "loinc"]


class CodeEntry(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    code: str
    description: str


class PhenotypeRule(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: str
    description: str
    type: Literal[
        "min_encounter_count",
        "time_window_days",
        "must_not_have",
        "must_have",
        "first_occurrence",
        "date_range",
        "days_before_index",
        "days_after_index",
    ]
    value: int | str


class PhenotypeReference(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    source: str
    section: str | None = None
    url: str | None = None


class Phenotype(BaseModel):
    """Machine-readable phenotype definition with plain-language documentation."""

    model_config = ConfigDict(str_strip_whitespace=True)

    id: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    name: str
    version: str
    description: str
    clinical_summary: str
    codes: dict[CodeSystem, list[CodeEntry]]
    rules: list[PhenotypeRule] = Field(default_factory=list)
    references: list[PhenotypeReference] = Field(default_factory=list)

    @field_validator("codes")
    @classmethod
    def require_at_least_one_code(
        cls, value: dict[CodeSystem, list[CodeEntry]]
    ) -> dict[CodeSystem, list[CodeEntry]]:
        if not value or not any(value.values()):
            raise ValueError("At least one coding system with codes is required")
        return value

    @model_validator(mode="after")
    def validate_code_lists_non_empty(self) -> "Phenotype":
        for system, entries in self.codes.items():
            if not entries:
                raise ValueError(f"Code list for '{system}' must not be empty")
        return self

    def all_codes(self) -> list[tuple[CodeSystem, CodeEntry]]:
        items: list[tuple[CodeSystem, CodeEntry]] = []
        for system, entries in self.codes.items():
            for entry in entries:
                items.append((system, entry))
        return items

    def code_values(self, system: CodeSystem) -> list[str]:
        return [entry.code for entry in self.codes.get(system, [])]
