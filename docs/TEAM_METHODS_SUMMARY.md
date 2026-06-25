# Team Methods Summary

**Open Phenotypes study:** `gi_doac_resumption`  
**Version:** 1.0.0  
**Audience:** Internal team brief + open-source documentation

---

## Research question

Among adults with **atrial fibrillation** on anticoagulation who undergo **endoscopic hemostasis** for major gastrointestinal bleeding, does **early DOAC or warfarin resumption within 7 days** compared with **delayed resumption (8–30 days)** reduce the **90-day composite of thromboembolic events**?

---

## Design at a glance

| Element | Specification |
|---------|----------------|
| Design | Target trial emulation (observational) |
| Data source | TriNetX US Collaborative Network (de-identified EHR) |
| Study period | Index events 2018-01-01 to 2022-12-31 |
| Exposure contrast | Cohort 1: Rx days 0–7 vs Cohort 2: Rx days 8–30 (mutually exclusive) |
| Assignment emulation | 1:1 nearest-neighbor propensity score matching |
| Landmark | Day 7 post-index endoscopy (immortal time correction) |
| Primary outcome window | Days 7–97 (90 days from landmark) |
| Primary outcome | Ischemic stroke (I63.x) + systemic embolism (I74.x) + PE (I26.x), inpatient-confirmed |

---

## Phenotype pipeline (open-phenotypes)

This repository encodes the study as four linked, validated phenotype definitions:

```
1. atrial_fibrillation        → Eligibility (who has AF)
2. endoscopic_hemostasis      → Index event (when bleed was treated)
3. doac_exposure              → Treatment strategy (early vs delayed restart)
4. composite_thromboembolism  → Primary outcome (did TE occur?)
```

View the full linked protocol:

```bash
open-phenotypes study explain gi_doac_resumption
```

---

## Why this matters methodologically

- **Target trial emulation** frames the observational analysis as if it were a randomized trial, improving causal interpretability.
- **Landmark analysis** addresses immortal time bias in the delayed-resumption cohort.
- **Propensity score matching** balances measured confounders between early and delayed resumers.
- **Open phenotype definitions** make cohort logic reproducible outside the TriNetX query builder.

---

## Reproducibility artifacts in this repo

| Artifact | Path |
|----------|------|
| Study manifest | `src/open_phenotypes/studies/gi_doac_resumption.yaml` |
| Phenotype YAML files | `src/open_phenotypes/phenotypes/*.yaml` |
| Validation CLI | `open-phenotypes validate <phenotype_id>` |
| Code export | `open-phenotypes codes <phenotype_id> --json` |

---

## Suggested citation language (draft)

> Phenotype and cohort definitions were specified using the open-source **open-phenotypes** library (v0.5.0), which encodes ICD-10-CM, CPT, and RxNorm code sets with plain-language documentation and automated validation. Study manifest: `gi_doac_resumption`.

---

## Limitations to acknowledge (from protocol)

- TriNetX does not export patient-level data natively for full clone-censor-weighting; landmark ITT is the primary analysis.
- Medication records reflect prescriptions, not adherence or dose.
- ICD/CPT/RxNorm codes must be verified and expanded in the query platform before final analysis.
- Day-level prescription date resolution should be confirmed in the local TriNetX network.

---

## Contact / contribution

Share phenotype corrections via GitHub issues or pull requests. When updating codes, run `pytest` and `open-phenotypes validate` before submitting changes.
