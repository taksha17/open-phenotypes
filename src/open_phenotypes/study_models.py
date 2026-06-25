"""Study protocol models linking phenotypes into a full analysis."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

PhenotypeRole = Literal[
    "eligibility",
    "index_event",
    "exposure",
    "primary_outcome",
    "secondary_outcome",
    "exclusion",
    "covariate",
]


class StudyPhenotypeLink(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    role: PhenotypeRole
    id: str
    label: str


class StudyDesign(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    type: str
    platform: str | None = None
    assignment: str | None = None
    landmark_day: int | None = None
    study_period: str | None = None


class StudyReference(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str
    document: str | None = None


class Study(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    name: str
    version: str
    description: str
    phenotypes: list[StudyPhenotypeLink]
    reference: StudyReference | None = None
    design: StudyDesign | None = None

    @model_validator(mode="after")
    def require_phenotype_links(self) -> "Study":
        if not self.phenotypes:
            raise ValueError("Study must link at least one phenotype")
        return self

    def phenotypes_by_role(self, role: PhenotypeRole) -> list[StudyPhenotypeLink]:
        return [link for link in self.phenotypes if link.role == role]
