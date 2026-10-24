# Article submission content

Material for the article planned for this product. The product code on the default branch is unchanged.

| Item | Value |
|------|-------|
| Target venue | Energy Geoscience – ویژه‌شماره‌ی «AI for Energy Systems and Subsurface Engineering» |
| Type | special |
| Deadline | 2026-10-31 |
| Official page | https://www.keaipublishing.com/en/journals/energy-geoscience/news/energy-geoscience-latest-impact-factor-47/ |
| Abstract rule (Elsevier / KeAi journal) | Single unstructured paragraph, no references, no undefined abbreviations; state objective, method, main results and conclusion. Typical length 150–250 words; keywords 4–6. |

## Title
Certified Facies Sets from Well Logs: Conformal Coverage, Per-Well Reliability and Stratigraphic Decoding on the SEG 2016 Hugoton Data

## Abstract (draft)
Machine-learning facies interpretation from well logs rarely states how uncertain each depth is. We present StratGuard, a framework that returns, for every depth, a calibrated set of admissible facies using split conformal prediction, decodes the facies sequence with a stratigraphic transition grammar, and refers depths with large sets to a geologist. We evaluated it on nine Kansas wells of the SEG 2016 Hugoton data set with well-level splits. Average empirical coverage reached the 0.90 target, but coverage in the worst well was only 0.75, which shows that a marginal guarantee does not hold well by well. Constrained decoding improved accuracy by only about one percentage point compared with the base classifier. The effect of a referral policy that is stricter near reservoir boundaries, per-class coverage and additional wells (for example FORCE 2020, after a licence check) are [to be measured]. The results are modest and are reported as they are: certified sets make the uncertainty of facies interpretation explicit and auditable, but coverage varies strongly between wells, so per-well calibration or more wells are needed before the sets are used in subsurface decisions.

**Keywords:** facies interpretation; well logs; conformal prediction; uncertainty quantification; subsurface engineering

## Before submitting
1. Replace every `[bracketed]` placeholder with values the team measured; nothing marked `[to be measured]` has a result yet.
2. Patent rule: do not disclose methods covered by this product's filed claims; a patent attorney must review before submission.
3. Add author names and affiliations; confirm the abstract limits in the venue's author guidelines (the limits above are typical for the venue family).
4. Numbers are the results recorded for this venue in the page database (owner's own runs). Check them against the paper-drafts before use; anything marked [to be measured] has not been measured.
5. The Word file for the submission system is in the platform repository (`outputs/abstracts/`).
