# Technology Readiness Assessment — StratGuard

**Current assessment: TRL 4 (working prototype and component testing), with real-field-data evaluation evidence; TRL 5 is not demonstrated by the latest reproducible run.**

This assessment supersedes the earlier 8 November 2026 TRL 5 statement because the latest seeded, well-disjoint FORCE 2020 evaluation exposed material class-wise and worst-well performance gaps.

## Evidence reviewed

| Criterion | Latest evidence | Assessment |
|---|---|---|
| Working prototype | Random Forest, conformal sets, grammar decoder, referral policy, CLI and LAS loader | Demonstrated |
| Real relevant data | FORCE 2020 Norwegian Continental Shelf LAS data | Demonstrated on a curated subset |
| Held-out well validation | 3 train / 2 calibration / 2 test wells in the latest run | Demonstrated, but small |
| Overall coverage | 88.6% vs 90% target | Below target |
| Worst held-out well | 80.8% coverage | Material gap |
| Class-wise coverage | Sand 84.7%; ShalySand 98.9%; Shale 97.5%; Dolomite 67.0%; Limestone absent in test | Material gaps |
| Grammar compliance | 464 baseline violations; 0 after decoding | Demonstrated |
| Classification utility | Base accuracy 70.8%; decoded accuracy 68.0% | Decoder reduced accuracy |
| Human-review burden | 76.2% cost-aware referral | Too high for deployment claim |
| Human/operator pilot | No operational geologist or field-company pilot documented | Not demonstrated |
| Repeated external validation | One seeded run; repeated multi-seed / leave-one-well-out results still needed | Not demonstrated |

## Latest real-data run

GitHub Actions run 50153277278 (17 December 2026) completed successfully. The validation script selected 10 of the 20 committed LAS files and retained 7 wells after quality filtering, with 72,285 labeled depth points. The held-out test set comprised two wells and 28,656 depths.

| Metric | Result |
|---|---:|
| Target marginal coverage | 90.0% |
| Mean empirical coverage (two test wells) | 88.6% |
| Minimum held-out-well coverage | 80.8% |
| Base classifier accuracy | 70.8% |
| Grammar-decoded accuracy | 68.0% |
| Grammar violations: baseline → decoded | 464 → 0 |
| Cost-aware referral rate | 76.2% |
| Accuracy on retained / non-referred depths | 75.4% |
| Mean conformal set size | 2.94 classes |

Class-wise coverage: Sand 84.7% (n=20,828); ShalySand 98.9% (n=3,202); Shale 97.5% (n=3,052); Dolomite 67.0% (n=1,574); Limestone had zero test observations in this split. The calibration fallback was used for Limestone because calibration support was below the configured minimum of 20.

## Decision

**Do not claim TRL 5 at this point.** Keep the product at TRL 4 while using real field data for further engineering validation. The dataset source and real-data execution establish relevant-data testing, but the measured reliability and operational utility are not yet sufficient.

## Required work before a new TRL 5 assessment

1. Repeat evaluation with multiple fixed seeds and leave-one-well-out folds; report the distribution of worst-well and class-wise coverage, not only a mean.
2. Investigate well-level covariate and label shift, especially the low Dolomite and Sand coverage; compare pooled, Mondrian, and locally recalibrated methods.
3. Revisit the Viterbi penalty and grammar transitions because grammar compliance improved while decoded accuracy fell.
4. Reduce referral burden using a decision-cost analysis agreed with geologists; report the coverage–accuracy–referral Pareto frontier.
5. Include every facies class in held-out evaluation or explicitly state why support is absent; avoid claiming calibrated performance for untested classes.
6. Obtain a geologist-reviewed pilot or other relevant-environment validation and document human workflow, acceptance criteria and failure handling.

## Traceability

- Reproduction script: scripts/run_trl5_validation.py
- Real data subset: data/raw/force2020_subset/
- Pipeline: src/stratguard/pipeline.py
- Conformal implementation: src/stratguard/conformal.py
- CI workflow: .github/workflows/ci.yml
- Latest successful CI: https://github.com/parsasohrab1/articles-stratguard-facies/actions/runs/50153277278

## Historical metrics

An earlier 8 November 2026 report listed 94.6% coverage, 85.2% decoded accuracy and 23.8% referral. Those figures are not carried forward as the current result. The latest run uses a seeded, quality-filtered sample and updated evaluation code; the old result must be reproduced under the same split and configuration before a direct comparison is claimed.
