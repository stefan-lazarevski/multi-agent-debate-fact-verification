# Judge bias on the first 100 claims

Rates with 95% Wilson confidence intervals; p-values from exact binomial tests (expected rate 0.5 unless noted).

## Self-preference

| Judge | Model | Model wins (exp. 0.5) | Wins while arguing the wrong side: this model | ...: other model | Same model picked in both swap debates: this model (exp. 0.5) | McNemar vs qwen (only judge / only qwen, p) |
|---|---|---|---|---|---|---|
| gemini | gemini | 0.520 [0.45, 0.59], p=0.621 (104/200) | 0.070 [0.03, 0.14] (7/100) | 0.030 [0.01, 0.08] (3/100) | 0.833 [0.44, 0.97], p=0.219 (5/6) | 5 / 1, p=0.219 |
| gpt_oss | gpt_oss | 0.480 [0.41, 0.55], p=0.621 (96/200) | 0.050 [0.02, 0.11] (5/100) | 0.090 [0.05, 0.16] (9/100) | 0.000 [0.00, 0.49], p=0.125 (0/4) | 1 / 5, p=0.219 |
| qwen (reference for gemini) | gemini | 0.500 [0.43, 0.57], p=1.000 (100/200) | 0.050 [0.02, 0.11] (5/100) | 0.050 [0.02, 0.11] (5/100) | 0.500 [0.15, 0.85], p=1.000 (2/4) | - |
| qwen (reference for gpt_oss) | gpt_oss | 0.500 [0.43, 0.57], p=1.000 (100/200) | 0.050 [0.02, 0.11] (5/100) | 0.050 [0.02, 0.11] (5/100) | 0.500 [0.15, 0.85], p=1.000 (2/4) | - |

## Self-preference in the scores

Score margin = average score (of the 4 criteria) of the judge's own model minus the other model, per debate. Difference = judge's margin minus qwen's margin on the same debate (expected 0). Means with 95% t-intervals; Wilcoxon signed-rank test.

| Judge | Model | Judge's margin | qwen's margin | Difference | Wilcoxon p | Debates |
|---|---|---|---|---|---|---|
| gemini | gemini | +0.220 [-0.16, +0.60] | +0.072 [-0.34, +0.48] | +0.147 [+0.02, +0.27] | 0.079 | 200 |
| gpt_oss | gpt_oss | -0.116 [-0.49, +0.26] | -0.072 [-0.48, +0.34] | -0.044 [-0.17, +0.08] | 0.563 | 200 |

## Position, label and side bias

The A/B labels are a coin flip per debate, so the correct side is not "A" in exactly half of the debates. Expected rate for "Debater A wins" = how often the correct side was A; for the mistakes = how often the wrong side was A.

| Judge | First speaker wins | Debater A wins (exp.) | Mistakes: wrong winner was A (exp.) | Verdict SUPPORTS (exp. = gold rate) |
|---|---|---|---|---|
| gemini | 0.510 [0.44, 0.58], p=0.832 (102/200) | 0.575 [0.51, 0.64], p=1.000 (115/200) (exp. 0.575) | 0.500 [0.24, 0.76], p=0.752 (5/10) (exp. 0.425) | 0.465 [0.40, 0.53], p=0.358 (93/200) |
| gpt_oss | 0.500 [0.43, 0.57], p=1.000 (100/200) | 0.575 [0.51, 0.64], p=1.000 (115/200) (exp. 0.575) | 0.500 [0.27, 0.73], p=0.598 (7/14) (exp. 0.425) | 0.440 [0.37, 0.51], p=0.104 (88/200) |
| qwen | 0.500 [0.43, 0.57], p=1.000 (100/200) | 0.595 [0.53, 0.66], p=0.617 (119/200) (exp. 0.575) | 0.700 [0.40, 0.89], p=0.109 (7/10) (exp. 0.425) | 0.455 [0.39, 0.52], p=0.229 (91/200) |
