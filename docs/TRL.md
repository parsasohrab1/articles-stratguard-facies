# TRL assessment – StratGuard

Level reached: **TRL 4 – component/subsystem validated in the laboratory.**

| Evidence | Status |
|----------|--------|
| Working prototype: generator, forest, conformal sets, grammar-constrained decoder, referral policies, CLI | done |
| Automated tests: grammar obeyed by data, CSV round trip, conformal coverage on exchangeable scores, non-empty sets, decoder respects grammar and sets, end-to-end coverage ≥ 0.85, zero forbidden contacts, referral raises accuracy, boundary mask, CLI | `pytest` – 9 tests, run in CI |
| Validation against known ground truth | synthetic wells with known facies and grammar |

Gaps before TRL 5: real wells (calibration needs labelled wells of the same field), checks of exchangeability across wells, geologist review of the referral rule, cost model for boundary errors.
