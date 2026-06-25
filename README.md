# Open Phenotypes

Open, validated clinical phenotype definitions for observational EHR research.

Each phenotype is a small YAML file with plain-English documentation, official codes (ICD-10-CM, CPT, RxNorm, LOINC), and study rules. **Study manifests** link phenotypes into full target trial emulation protocols.

No web server. No LLM. Just reproducible cohort building blocks.

## Quick start

```bash
cd open-phenotypes
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

pytest
```

## CLI

```bash
# Phenotypes
open-phenotypes list
open-phenotypes explain atrial_fibrillation
open-phenotypes codes doac_exposure --json
open-phenotypes validate composite_thromboembolism

# Full study pipeline (links all phenotypes)
open-phenotypes study list
open-phenotypes study explain gi_doac_resumption
```

## GI protocol study (`gi_doac_resumption`)

Maps your team's TriNetX target trial emulation into four linked phenotypes:

```
atrial_fibrillation        → eligibility
endoscopic_hemostasis      → index event
doac_exposure              → treatment (early vs delayed)
composite_thromboembolism  → primary outcome
```

**Team brief:** [docs/TEAM_METHODS_SUMMARY.md](docs/TEAM_METHODS_SUMMARY.md)

## Phenotypes

| ID | Role in study | Codes |
|----|---------------|-------|
| `atrial_fibrillation` | Eligibility | ICD-10-CM |
| `endoscopic_hemostasis` | Index event | CPT |
| `doac_exposure` | Exposure | RxNorm |
| `composite_thromboembolism` | Primary outcome | ICD-10-CM |

## Use as a library

```python
from open_phenotypes import load_study, load_phenotype

study = load_study("gi_doac_resumption")
for link in study.phenotypes:
    phenotype = load_phenotype(link.id)
    print(link.role, link.label, phenotype.code_values("icd10_cm"))
```

## Adding a phenotype

Create `src/open_phenotypes/phenotypes/my_phenotype.yaml`, then:

```bash
open-phenotypes validate my_phenotype
pytest
```

## License

Apache-2.0
