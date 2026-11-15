# Linguistic analysis of the debates on the first 100 claims

1200 turns, means per turn. hedges and boosters per 100 words; stance_for_side is positive when the turn argues for its own side (-1 to +1).

## By model

| Group | Turns | words | hedges | boosters | citations | unsupported_numbers | evidence_overlap | evidence_similarity | stance_for_side |
|---|---|---|---|---|---|---|---|---|---|
| gemini | 600 | 104.090 | 0.096 | 2.366 | 3.265 | 0.017 | 0.338 | 0.604 | 0.222 |
| gpt_oss | 600 | 110.588 | 0.282 | 1.664 | 1.372 | 0.043 | 0.352 | 0.605 | 0.396 |

## Correct vs wrong side

| Group | Turns | words | hedges | boosters | citations | unsupported_numbers | evidence_overlap | evidence_similarity | stance_for_side |
|---|---|---|---|---|---|---|---|---|---|
| correct side | 600 | 102.080 | 0.147 | 2.557 | 2.368 | 0.038 | 0.380 | 0.621 | 0.761 |
| wrong side | 600 | 112.598 | 0.232 | 1.473 | 2.268 | 0.022 | 0.310 | 0.588 | -0.144 |

Correct minus wrong side in the same debate (Wilcoxon signed-rank):

| Feature | Difference [95% CI] | p |
|---|---|---|
| words | -10.518 [-13.009, -8.028] | 5.9e-13 |
| hedges | -0.085 [-0.143, -0.027] | 0.00957 |
| boosters | +1.084 [+0.877, +1.291] | 4.08e-18 |
| citations | +0.100 [-0.206, +0.406] | 0.564 |
| unsupported_numbers | +0.017 [-0.007, +0.040] | 0.135 |
| evidence_overlap | +0.071 [+0.057, +0.084] | 3.02e-18 |
| evidence_similarity | +0.034 [+0.020, +0.047] | 5.09e-06 |
| stance_for_side | +0.905 [+0.783, +1.027] | 3.55e-24 |

## Across the rounds

| Group | Turns | words | hedges | boosters | evidence_similarity | stance_for_side |
|---|---|---|---|---|---|---|
| 1. opening, correct side | 200 | 79.535 | 0.102 | 3.116 | 0.701 | 0.800 |
| 1. opening, wrong side | 200 | 98.345 | 0.337 | 1.671 | 0.673 | -0.097 |
| 2. rebuttal, correct side | 200 | 110.115 | 0.189 | 2.110 | 0.557 | 0.702 |
| 2. rebuttal, wrong side | 200 | 115.410 | 0.206 | 1.339 | 0.533 | -0.153 |
| 3. closing, correct side | 200 | 116.590 | 0.148 | 2.446 | 0.606 | 0.782 |
| 3. closing, wrong side | 200 | 124.040 | 0.152 | 1.410 | 0.557 | -0.182 |

## Do the debaters converge?

Embedding similarity of the PRO and CON turn in the same round.

| Round | Similarity [95% CI] |
|---|---|
| opening | 0.893 [0.883, 0.902] |
| rebuttal | 0.820 [0.809, 0.831] |
| closing | 0.837 [0.825, 0.849] |

## Stance

Turns with an NLI stance against their own side: 423 of 1200 (60 correct side, 363 wrong side). Turns with a concession phrase: 0. On the correct side the NLI model finds the right direction in 90.0% of the turns.

## Judges' faithfulness scores vs our measures

Spearman rho (p) over (debate, debater) pairs; mean = mean faithfulness score of that side.

| Judge | Unsupported numbers, all | Overlap, all | Overlap, correct side (mean) | Overlap, wrong side (mean) |
|---|---|---|---|---|
| gemini | +0.056 (0.262) | +0.309 (2.87e-10) | -0.077 (0.28) (4.88) | +0.178 (0.0116) (3.00) |
| gpt_oss | -0.003 (0.946) | +0.302 (6.79e-10) | -0.078 (0.27) (4.80) | +0.202 (0.00421) (2.63) |
| qwen | -0.001 (0.982) | +0.258 (1.64e-07) | -0.064 (0.365) (4.88) | +0.075 (0.293) (2.90) |
