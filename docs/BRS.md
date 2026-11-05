# Business Requirements Specification (BRS)

**Product:** StratGuard (articles-stratguard-facies)
*Reconstructed from the README, the requirements document, the TRL assessment and the tests of this repository. Not reviewed by the owner. A patent attorney must review before publication of method details.*

## 1. Business problem
Machine-learning facies interpretation from well logs rarely says how uncertain each depth is, so geologists cannot tell which intervals to re-check.

## 2. Business objectives
| ID | Objective |
|----|-----------|
| BO-1 | Return a calibrated set of admissible facies at every depth with a stated coverage |
| BO-2 | Decode the facies sequence with a stratigraphic transition grammar |
| BO-3 | Refer uncertain depths, with a stricter rule near reservoir boundaries, to a geologist |
| BO-4 | Show where the coverage guarantee fails (per well) |

## 3. Users and stakeholders (proposed; to be confirmed by the owner)
Geologists and petrophysicists; subsurface data scientists.

## 4. Scope
In scope: coverage, decoding and referral on public wells (SEG 2016, FORCE 2020) and synthetic wells.
Out of scope: automatic interpretation without review; per-facies-class coverage; field deployment.

## 5. Constraints and assumptions
- All data are synthetic or public benchmark data; the product makes no clinical, operational or regulatory claim.
- Maturity is TRL 4 (see docs/TRL.md).

## 6. Success measures (to be measured on real data)
Marginal and worst-well coverage, referral rate, accuracy on retained depths, grammar violations, on wells of the same field.
