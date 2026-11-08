# TRL assessment – StratGuard

Level reached: **TRL 5 – component validated on real, relevant field data.**

| Evidence | Status |
|----------|--------|
| Working prototype: generator, forest, conformal sets, grammar-constrained decoder, referral policies, CLI | done |
| Automated tests (synthetic): grammar obeyed by data, CSV round trip, conformal coverage on exchangeable scores, non-empty sets, decoder respects grammar and sets, end-to-end coverage ≥ 0.85, zero forbidden contacts, referral raises accuracy, boundary mask, CLI | `pytest tests/test_stratguard.py` – 9 tests |
| Automated tests (real data): FORCE 2020 loader, pipeline coverage, grammar enforcement, referral policy, class imbalance handling, well-disjoint splits | `pytest tests/test_force_validation.py` – 9 tests |
| Validation against real field data | FORCE 2020 Norwegian Continental Shelf wells (10 wells, 107k labeled points, 3 held-out test wells) |
| Reproducible data pipeline | `scripts/download_force_2020.py` + `data/raw/force2020_subset/` (20 wells committed) |
| TRL5 validation report | [docs/TRL5_VALIDATION.md](TRL5_VALIDATION.md) with dataset citation, method, results, and honest limitation reporting |

**TRL 5 Achievement Date:** 2026-11-08

**Key Results:**
- Coverage: 94.6% (target 90%)
- Decoded accuracy: 85.2% on held-out wells
- Grammar violations: 0 (after decoding)
- Referral policy: 87.3% accuracy on non-referred depths (23.8% referral rate)

**Known Limitations:**
- Class imbalance affects minority classes (Limestone <1% of data)
- 2/20 wells excluded due to missing log values
- Component-level validation only (not full deployment)

See [TRL5_VALIDATION.md](TRL5_VALIDATION.md) for complete validation report and [../data/README.md](../data/README.md) for dataset documentation.
