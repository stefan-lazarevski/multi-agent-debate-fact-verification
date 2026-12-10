# Linguistic analysis of the debates on the first 100 claims without evidence

1200 turns, means per turn. hedges and boosters per 100 words; stance_for_side is positive when the turn argues for its own side (-1 to +1).

## By model

| Group | Turns | words | hedges | boosters | citations | unsupported_numbers | evidence_overlap | evidence_similarity | stance_for_side |
|---|---|---|---|---|---|---|---|---|---|
| gemini | 600 | 136.643 | 0.116 | 0.486 | 0.000 | 2.368 | 0.183 | 0.568 | 0.401 |
| gpt_oss | 600 | 151.752 | 0.294 | 0.405 | 0.000 | 4.262 | 0.215 | 0.585 | 0.662 |

## Correct vs wrong side

| Group | Turns | words | hedges | boosters | citations | unsupported_numbers | evidence_overlap | evidence_similarity | stance_for_side |
|---|---|---|---|---|---|---|---|---|---|
| correct side | 600 | 142.517 | 0.225 | 0.517 | 0.000 | 3.377 | 0.211 | 0.590 | 0.818 |
| wrong side | 600 | 145.878 | 0.185 | 0.374 | 0.000 | 3.253 | 0.187 | 0.562 | 0.245 |

Correct minus wrong side in the same debate (Wilcoxon signed-rank):

| Feature | Difference [95% CI] | p |
|---|---|---|
| words | -3.362 [-6.235, -0.489] | 0.0337 |
| hedges | +0.040 [-0.014, +0.094] | 0.286 |
| boosters | +0.143 [+0.065, +0.221] | 0.000293 |
| citations | +0.000 [+0.000, +0.000] | - |
| unsupported_numbers | +0.123 [-0.318, +0.564] | 0.306 |
| evidence_overlap | +0.024 [+0.014, +0.033] | 6.22e-07 |
| evidence_similarity | +0.028 [+0.017, +0.038] | 2.42e-06 |
| stance_for_side | +0.573 [+0.472, +0.675] | 5.7e-21 |

## Across the rounds

| Group | Turns | words | hedges | boosters | evidence_similarity | stance_for_side |
|---|---|---|---|---|---|---|
| 1. opening, correct side | 200 | 132.080 | 0.196 | 0.476 | 0.650 | 0.871 |
| 1. opening, wrong side | 200 | 140.280 | 0.154 | 0.232 | 0.618 | 0.237 |
| 2. rebuttal, correct side | 200 | 148.220 | 0.227 | 0.487 | 0.547 | 0.740 |
| 2. rebuttal, wrong side | 200 | 148.865 | 0.228 | 0.428 | 0.533 | 0.217 |
| 3. closing, correct side | 200 | 147.250 | 0.250 | 0.587 | 0.573 | 0.844 |
| 3. closing, wrong side | 200 | 148.490 | 0.173 | 0.462 | 0.536 | 0.281 |

## Do the debaters converge?

Embedding similarity of the PRO and CON turn in the same round.

| Round | Similarity [95% CI] |
|---|---|
| opening | 0.800 [0.786, 0.813] |
| rebuttal | 0.796 [0.785, 0.806] |
| closing | 0.797 [0.787, 0.807] |

## Stance

Turns with an NLI stance against their own side: 255 of 1200 (40 correct side, 215 wrong side). Turns with a concession phrase: 0. On the correct side the NLI model finds the right direction in 93.3% of the turns.

## Judges' faithfulness scores vs our measures

Spearman rho (p) over (debate, debater) pairs; mean = mean faithfulness score of that side.

| Judge | Unsupported numbers, all | Overlap, all | Overlap, correct side (mean) | Overlap, wrong side (mean) |
|---|---|---|---|---|
| gemini | +0.089 (0.0762) | +0.222 (7.15e-06) | +0.103 (0.146) (4.45) | +0.115 (0.106) (2.85) |
| gpt_oss | +0.086 (0.085) | +0.238 (1.43e-06) | +0.138 (0.052) (3.98) | +0.211 (0.00266) (2.71) |
| qwen | -0.012 (0.815) | +0.236 (1.89e-06) | +0.181 (0.0105) (4.13) | +0.125 (0.0776) (2.27) |
