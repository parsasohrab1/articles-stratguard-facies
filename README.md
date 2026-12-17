# StratGuard — uncertainty-aware facies interpretation from well logs

StratGuard combines a Random Forest facies classifier, split-conformal prediction sets, stratigraphic-grammar-constrained Viterbi decoding, and a geologist-referral policy. It is a research prototype; it is not connected to a live logging-while-drilling system or an operational geology workflow.

> **Current readiness: TRL 4; real-field evaluation completed, but TRL 5 is not demonstrated.** The latest reproducible FORCE 2020 run (17 December 2026, seed 42, optional class-conditional calibration) exposes material class-wise and well-wise coverage gaps and a high referral burden. The previous TRL 5 label and 8 November summary are superseded by the latest run. See docs/TRL.md and docs/TRL5_VALIDATION.md.

## Current FORCE 2020 evaluation (17 December 2026)

- 20 LAS files were available in the repository subset; a seeded selection of 10 produced **7 usable wells** after quality filters.
- **72,285 labeled depth points** remained; 3 of the 10 selected wells were excluded for low label fraction or excessive missing logs.
- Well-disjoint split: 3 training wells, 2 calibration wells and 2 held-out test wells (28,656 test depths).
- Pooled headline coverage was **88.6%** against a 90% target; minimum held-out-well coverage was **80.8%**.
- Class-wise coverage: Sand 84.7% (n=20,828), ShalySand 98.9% (n=3,202), Shale 97.5% (n=3,052), Dolomite 67.0% (n=1,574); Limestone had no test examples in this split.
- Base accuracy was 70.8%; decoded accuracy was 68.0%. Grammar violations fell from 464 to 0.
- Cost-aware referral retained 75.4% accuracy on the retained depths, but referred **76.2%** of test depths. Mean conformal set size was 2.94 classes.

These results are not adequate evidence for operational use or a TRL 5 claim. In particular, class-wise and worst-well performance, the absent Limestone support, lower decoded accuracy, and the referral burden require remediation. The numbers are a single seeded experiment, not a population-wide guarantee.

## Pipeline

| Stage | Implementation |
|---|---|
| Input | LAS loader and CSV interface |
| Classifier | Random Forest using GR, resistivity, density and neutron logs |
| Uncertainty | Split-conformal sets; pooled default or optional class-conditional thresholds with pooled fallback below min_class_count |
| Sequence constraints | Viterbi decoder using the facies grammar |
| Human review | Plain and cost-aware referral rules |
| Audit | Per-well and per-class support, coverage, accuracy, set size and referral metrics |

## Reproduce

~~~bash
pip install -e ".[dev]"
pytest -q

# Synthetic smoke test only
stratguard run --wells 10 --out results/synthetic

# Real FORCE 2020 evaluation (uses the committed curated subset)
python scripts/run_trl5_validation.py --max-wells 10 --class-conditional --output-dir results/force-class-conditional
~~~

The CI run records the selected well IDs, filters, metrics and criteria in its logs. Do not mix synthetic smoke-test scores with field-data results.

## Rejection remediation — Computers & Geosciences

The paper CAGEO-D-26-02428 was desk-rejected for mandatory submission non-compliance: the manuscript lacked a detailed **Computer Code Availability** section and the code repository/README was judged insufficient for the journal checklist. This is not a scientific peer-review rejection. Before a fresh submission, include a complete code-availability section linking this functional repository and satisfy all required highlights, cover letter, authorship statement, manuscript length, single-column layout, line numbering and reference-format requirements. A transfer invitation is optional and has not been accepted.

## Scope and limitations

- No live field pilot with an operating company or geologist has been documented.
- Calibration is evaluated on only two calibration wells in the latest run; well-level distribution shift is evident.
- Limestone has sparse representation and no held-out support in the latest seed.
- The class-conditional variant did not resolve worst-well or Dolomite under-coverage.
- Decoding removed forbidden transitions but reduced accuracy versus the base classifier in this run.
- A larger, repeated leave-well-out evaluation, stronger class-imbalance methods, calibration diagnostics and a user-in-the-loop field pilot are required before reconsidering TRL 5.
