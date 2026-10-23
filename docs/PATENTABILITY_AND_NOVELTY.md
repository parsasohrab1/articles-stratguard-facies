# StratGuard — measured results, novelty and patentability notes (preliminary, NOT legal advice)

## Measured (run_wells.py, public Hugoton facies wells, leave-one-well-out, 3 seeds, RF classifier, alpha = 0.1, abstain if set > 2)
| Quantity | Value |
|---|---|
| mean set coverage (target 0.90) | 0.901 |
| worst single-well coverage | 0.747 (guarantee is marginal over wells, not per well) |
| mean set size (of 9 facies) | 2.80 |
| exact accuracy argmax / set-constrained Viterbi | 0.514 / 0.525 |
| adjacent-facies accuracy argmax / Viterbi | 0.907 / 0.911 |
| abstained fraction at max_set=2 | 0.515 |
| Viterbi accuracy on the non-abstained depths | 0.578 |
Honest reading: coverage holds on average, the depth-coherent decoding gives a small (+1 point) accuracy gain, and abstention buys only a modest
accuracy rise because the base classifier is weak on this data (sets are large). Stronger classifiers, other fields, calibration well
count and weight tuning are **[to be measured]**. No claim of superiority over contest winners is made.

## Prior-art search (Google Patents, run 2026-10-23; log in docs/prior_art_search_google_patents.md)
Queries: conformal prediction + well log/lithology/facies; HMM/Viterbi facies sequence; uncertainty for well-log interpretation; coverage-guaranteed lithology sets.
- **US7433851B2 (Schlumberger, priority 2003-01-24; legal status: Expired - Fee Related, expires 2024-01-30)** — claim 1: neural network infers class probabilities
  *plus* integrating class sequencing knowledge to optimise those probabilities (lithology / rock type / petrophysical classes). This is the prior art for the
  *decoding* part of StratGuard (probabilities + learned sequence knowledge). It is expired, so it is free to use, but it **destroys novelty of any claim to the decoding alone**.
- US12360277B2 (Schlumberger, 2020): uncertainty analysis for neural networks on geophysical data (reconstruction setting; to be read in full for overlap with "uncertainty-gated" claims).
- No result for conformal prediction / coverage-guaranteed prediction sets applied to well-log facies or lithology (0 relevant hits in 4 queries). Not proof of absence: Google Patents
  keyword search is incomplete; Espacenet, Lens, WIPO PatentScope, USPTO and CNIPA and Iranian IPO searches by a professional are still needed.
- Academic prior art (not patents): conformal prediction is known in machine learning (Vovk, Angelopoulos & Bates); conformal use in geoscience is emerging and must be searched in the literature before any claim.

## Preliminary patentability view (updated)
Decoding alone: not patentable (expired US7433851B2). Candidate claim: *using conformal prediction sets calibrated on held-out wells to restrict the state space of the sequence decoder and
to route intervals with large sets to manual interpretation*. No patent hit found for it; novelty plausible but narrow; inventive step arguable (combination of two known techniques).
Overall: low-to-moderate. **Not legal advice; attorney decision needed.** Recommendation unchanged: file before publishing.

## Must not be disclosed before filing
Everything in `stratguard/core.py` (the set-constrained decoding and abstention workflow) is the potentially patentable subject; the paper should
wait for the filing date, or be restricted to results and a high-level description cleared by the attorney.
