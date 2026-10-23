# StratGuard — development status (branch `develop`)
First development pass from the SRS in README.md (2026-10-23).
| SRS item | Status |
|---|---|
| FR-01 CSV (depth, GR, RES, DEN, NEU, facies) | done: `load_wells_csv` (any feature columns, optional well column, validation); adapter `load_seg2016` for the public SEG 2016 wells |
| FR-02 base classifier with CV | RandomForest implemented; the cross-validation step is **replaced by held-out calibration wells + leave-one-well-out evaluation** (no inner CV loop) |
| FR-03 conformal sets at coverage 1-alpha | done (split conformal, LAC score, calibration on whole wells) |
| FR-04 Viterbi constrained to sets and grammar | done; the "grammar" is the **learned transition matrix** (soft), not a hand-written list of allowed sequences |
| FR-05 referral by set size | done (`referral_flag`) |
| FR-06 coverage / referral rate / accuracy report | done in `stratguard.evaluate` (JSON) |
| SRS section 4: cost-aware referral | implemented (`referral.py`): expected confusion cost with a reservoir/non-reservoir boundary factor; reservoir classes and factor are user choices, not calibrated |
| Interfaces: CSV in/out, CLI, save/load model | done: `python -m stratguard fit|predict|evaluate-seg` |
| Performance: 1000 m well < 30 s | met (tested on a 6667-sample well) |
Tests: `python -m pytest tests -q` (5 pass).
## Measured on real wells (SEG 2016, 9 wells, leave-one-well-out, 3 seeds, alpha = 0.1; `results/loo.json`)
coverage 0.897 (worst well 0.747); mean set size 2.78 of 9; accuracy argmax 0.524, decoded 0.517; adjacent-facies accuracy 0.909; referral rate (set size > 2) 0.50.
Matched-referral-rate comparison (same 50% referral): accuracy on kept depths 0.589 (size policy) vs 0.549 (cost policy); **mean confusion cost on kept depths 0.848 (size policy) vs 0.581 (cost policy)** with reservoir = classes SS and CSiS and boundary factor 3 (choices for illustration). The cost-aware policy trades some accuracy for fewer costly confusions; its advantage depends on the chosen cost matrix and the threshold was set on each test well's own score distribution (matched-rate analysis), so it is not a deployable threshold. Single dataset, one classifier, no significance test.
## Improvement round 2 (2026-10-23): depth-context features (`stratguard/features.py`, `run_context.py`, `results/context_features.json`)
Rolling mean/std (windows 5 and 15 samples) and first difference of every log inside each well, same leave-one-well-out protocol, 3 seeds:
| | baseline (7 features) | with context (49 features) |
|---|---|---|
| coverage (target 0.90) | 0.897 | 0.903 |
| worst-well coverage | 0.747 | **0.820** |
| mean set size | 2.78 | 2.71 |
| argmax accuracy | 0.524 | **0.556** |
| decoded (Viterbi) accuracy | 0.517 | 0.530 |
| referral rate (set size > 2) | 0.505 | 0.438 |
| accuracy on kept depths (size policy) | 0.589 | 0.601 |
Context features give a real but modest gain (+3 points accuracy, worst-well coverage +7 points). **With context features the Viterbi decoder is worse than plain argmax (0.530 vs 0.556): the context windows already carry the depth smoothing, so the "set-constrained decoding" part of the method adds nothing here and even hurts** — this weakens the novelty claim (decoding was prior art anyway; US7433851B2). The certified sets and the cost-aware referral are what remain. Single dataset; no significance test.
## Prior art (updated; SRS section 4 says no combination was found)
A Google Patents search found US7433851B2 (Schlumberger, expired 2024-01-30), whose claim 1 covers neural-network class probabilities plus class-sequencing knowledge for lithology, i.e. the decoding part. No hit for conformal sets in well-log facies, but the search is partial. See docs/PATENTABILITY_AND_NOVELTY.md. **Keep this repo Private and do not publish before the patent decision.**
## Synthetic data policy
The SRS appendix proposes synthetic wells; they are used only as labelled fixtures in unit tests. All reported numbers come from real SEG 2016 wells.
## Next steps
Stronger classifier, more wells (FORCE 2020), calibration of costs with a petrophysicist, hand-written stratigraphic grammar option, per-class (Mondrian) coverage, full patent search.
