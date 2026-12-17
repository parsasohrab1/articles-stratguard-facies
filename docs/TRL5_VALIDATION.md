# FORCE 2020 Real-Data Evaluation — StratGuard

**Evaluation date:** 17 December 2026  
**Run:** GitHub Actions 50153277278  
**Status:** Real-data evaluation completed; **TRL 5 not demonstrated**  
**Target:** Split-conformal marginal coverage of 90% (alpha 0.10)  
**Calibration:** Class-conditional (Mondrian) with pooled fallback for classes with fewer than 20 calibration observations  
**Random seed:** 42

## 1. Dataset and sample selection

Source: FORCE 2020 Machine Learning Competition Well Log Dataset, Norwegian Continental Shelf, Zenodo DOI 10.5281/zenodo.4351156 (CC BY 4.0, according to the dataset record).

The repository subset contains 20 LAS files. The script selected 10 wells using seed 42; seven passed quality filters and three were excluded for low labeled fraction or excessive missing log values.

- Usable wells: **7**
- Total labeled depths: **72,285**
- Split: 3 training wells, 2 calibration wells, 2 held-out test wells
- Held-out test depths: **28,656**
- Calibration fallback: class index 3 (Limestone), because its calibration support was below 20

Class distribution over all loaded wells:
- Sand: 57,701 (79.8%)
- ShalySand: 4,854 (6.7%)
- Shale: 6,528 (9.0%)
- Limestone: 75 (0.1%)
- Dolomite: 3,127 (4.3%)

The latest split does not include Limestone in the held-out test set. No test-performance claim is made for Limestone.

## 2. Results

### Aggregate metrics

| Metric | Result |
|---|---:|
| Target coverage | 90.0% |
| Empirical coverage | 88.6% |
| Minimum held-out-well coverage | 80.8% |
| Base classifier accuracy | 70.8% |
| Decoded accuracy | 68.0% |
| Baseline grammar violations | 464 |
| Decoded grammar violations | 0 |
| Plain referral | 73.0% |
| Cost-aware referral | 76.2% |
| Cost-aware accuracy on non-referred depths | 75.4% |
| Mean conformal set size | 2.94 |
| Decoded predictions outside set | 2 |

### Per-well metrics

| Held-out well | Depths | Coverage | Base accuracy | Decoded accuracy | Cost-aware referral |
|---|---:|---:|---:|---:|---:|
| 15_9-23 | 10,896 | 96.4% | 79.1% | 79.9% | 56.3% |
| 25_5-1 | 17,760 | 80.8% | 65.8% | 60.6% | 88.4% |

### Class-wise metrics

| Class | Support | Coverage | Decoded accuracy |
|---|---:|---:|---:|
| Sand | 20,828 | 84.7% | 78.7% |
| ShalySand | 3,202 | 98.9% | 7.5% |
| Shale | 3,052 | 97.5% | 93.5% |
| Limestone | 0 | Not estimable | Not estimable |
| Dolomite | 1,574 | 67.0% | 0.0% |

These results show that aggregate coverage hides serious class and well heterogeneity. ShalySand has high set coverage but extremely low decoded accuracy; Dolomite has substantial under-coverage and no decoded accuracy. The cost-aware rule retains a higher-accuracy subset but does so by referring over three quarters of test depths. This is not currently an acceptable operational burden.

## 3. Interpretation

The grammar decoder removed all 464 forbidden transitions, but decoded accuracy fell from 70.8% to 68.0%. Therefore zero grammar violations alone is not evidence that the decoder improves interpretation quality.

The overall coverage shortfall is 1.4 percentage points, and the weakest held-out well reaches only 80.8%. Class-conditional calibration did not eliminate distribution shift between wells. The Limestone fallback and the absence of Limestone test support mean that no performance statement can be made for that class in this split.

## 4. TRL assessment

The run demonstrates that the prototype can ingest selected real LAS well logs, train/calibrate on well-disjoint partitions, and produce geologically constrained outputs and audit metrics. However, the observed coverage gaps, accuracy loss after decoding, high referral burden, small number of held-out wells and missing Limestone test support mean that **TRL 5 is not demonstrated** by this evaluation. Retain the product at TRL 4 pending repeated external validation and a geologist-reviewed pilot.

## 5. Next experiments

1. Run multiple pre-registered seeds and leave-one-well-out folds.
2. Compare pooled, class-conditional and local/well-adaptive calibration using identical splits.
3. Add class-balanced learning and probability calibration; report per-class precision/recall/F1 and confusion matrices.
4. Tune transition grammar and Viterbi penalties only on training/validation wells; evaluate on untouched wells.
5. Optimize referral against a geologist-approved decision-cost matrix and report full Pareto curves.
6. Require minimum held-out support for every facies class or clearly mark class performance as not estimable.

## 6. Reproduction

~~~bash
pip install -e ".[dev]"
python scripts/run_trl5_validation.py --max-wells 10 --class-conditional --output-dir results/force-class-conditional
~~~

The workflow also runs pytest and a synthetic smoke test. Synthetic output is not combined with field metrics.
