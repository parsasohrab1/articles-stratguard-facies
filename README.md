# StratGuard – certified facies interpretation from well logs

Facies interpretation that returns, at every depth, a **calibrated set of admissible facies** (split conformal prediction), decodes the sequence with a
**stratigraphic grammar**, and **refers uncertain depths to a geologist**, with a stricter rule near reservoir boundaries.

**Maturity: TRL 4** (component validated in the laboratory on synthetic wells with known facies). See [docs/TRL.md](docs/TRL.md). The original requirements are in [docs/SRS.md](docs/SRS.md).
Moving to TRL 5 needs real, labelled wells (`stratguard run --csv well1.csv well2.csv ...`, columns `depth,GR,RES,DEN,NEU,facies`).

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

## Lab result (12 synthetic wells, 6 000 test depths, α = 0.1, seed 0; not a field claim)
Empirical coverage 0.903 (target 0.90). The base forest has 0.726 accuracy and 119 forbidden contacts; decoding removes all forbidden contacts (0) and gives 0.738.
The cost-aware policy refers 42 % of depths and the remaining depths are 0.826 accurate. Sets are 1.54 facies on average.
