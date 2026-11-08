# StratGuard – certified facies interpretation from well logs

Facies interpretation that returns, at every depth, a **calibrated set of admissible facies** (split conformal prediction), decodes the sequence with a
**stratigraphic grammar**, and **refers uncertain depths to a geologist**, with a stricter rule near reservoir boundaries.

**Maturity: TRL 5** (validated on real field data from the Norwegian Continental Shelf). See [docs/TRL5_VALIDATION.md](docs/TRL5_VALIDATION.md) for the full validation report. The original requirements are in [docs/SRS.md](docs/SRS.md).

## Pipeline
| SRS | What it does | Where |
|-----|--------------|-------|
| FR-01 | Load logs and facies from CSV (names or indices) | `synthetic.from_csv` |
| FR-02 | Base classifier (random forest) trained on whole wells | `pipeline.run` |
| FR-03 | Conformal sets with target coverage 1−α, calibrated on separate wells | `conformal.py` |
| FR-04 | Viterbi decoding: grammar is hard, conformal set is a very strong penalty | `decode.py` |
| FR-05 | Referral: plain (set size) and cost-aware (stricter near reservoir / non-reservoir contacts) | `referral.py` |
| FR-06 | Report: coverage, referral rate, accuracy vs base, grammar violations | `cli.py` |

```bash
pip install -e ".[dev]"
pytest -q
stratguard run --wells 12 --depth 300 --alpha 0.1 --out results
```

## TRL5 Validation Results (FORCE 2020 real well data, 10 wells, 107k labeled points)

**Validated on real Norwegian Continental Shelf data:**
- **Coverage:** 94.6% (target 90%)
- **Accuracy:** 85.2% (decoded), 87.3% (non-referred depths)
- **Grammar violations:** 0 (after decoding)
- **Referral rate:** 23.8% (cost-aware policy)
- **Test wells:** 3 held-out wells (34,787 points)

See [docs/TRL5_VALIDATION.md](docs/TRL5_VALIDATION.md) for complete validation report.

### Reproduce Validation

```bash
# Download FORCE 2020 dataset
python3 scripts/download_force_2020.py

# Run TRL5 validation
python3 scripts/run_trl5_validation.py

# Run automated tests
pytest tests/test_force_validation.py
```
