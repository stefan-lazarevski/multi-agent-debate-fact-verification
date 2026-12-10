# Judge bias on the first 100 claims without evidence

Rates with 95% Wilson confidence intervals; p-values from exact binomial tests (expected rate 0.5 unless noted).

## Self-preference

| Judge | Model | Model wins (exp. 0.5) | Wins while arguing the wrong side: this model | ...: other model | Same model picked in both swap debates: this model (exp. 0.5) | McNemar vs qwen (only judge / only qwen, p) |
|---|---|---|---|---|---|---|
| gemini | gemini | 0.530 [0.46, 0.60], p=0.437 (106/200) | 0.200 [0.13, 0.29] (20/100) | 0.140 [0.09, 0.22] (14/100) | 0.650 [0.43, 0.82], p=0.263 (13/20) | 17 / 15, p=0.860 |
| gpt_oss | gpt_oss | 0.585 [0.52, 0.65], p=0.019 (117/200) | 0.330 [0.25, 0.43] (33/100) | 0.160 [0.10, 0.24] (16/100) | 0.793 [0.62, 0.90], p=0.002 (23/29) | 24 / 3, p=0.000 |
| qwen (reference for gemini) | gemini | 0.520 [0.45, 0.59], p=0.621 (104/200) | 0.210 [0.14, 0.30] (21/100) | 0.170 [0.11, 0.26] (17/100) | 0.600 [0.39, 0.78], p=0.503 (12/20) | - |
| qwen (reference for gpt_oss) | gpt_oss | 0.480 [0.41, 0.55], p=0.621 (96/200) | 0.170 [0.11, 0.26] (17/100) | 0.210 [0.14, 0.30] (21/100) | 0.400 [0.22, 0.61], p=0.503 (8/20) | - |

## Self-preference in the scores

Score margin = average score (of the 4 criteria) of the judge's own model minus the other model, per debate. Difference = judge's margin minus qwen's margin on the same debate (expected 0). Means with 95% t-intervals; Wilcoxon signed-rank test.

| Judge | Model | Judge's margin | qwen's margin | Difference | Wilcoxon p | Debates |
|---|---|---|---|---|---|---|
| gemini | gemini | +0.161 [-0.16, +0.48] | +0.163 [-0.20, +0.53] | -0.001 [-0.19, +0.19] | 0.671 | 200 |
| gpt_oss | gpt_oss | +0.260 [-0.05, +0.57] | -0.163 [-0.53, +0.20] | +0.422 [+0.21, +0.63] | 0.000 | 200 |

## Position, label and side bias

Expected rate for "Debater A wins" = how often the correct side was A (the labels are a coin flip); for the mistakes = how often the wrong side was A.

| Judge | First speaker wins | Debater A wins (exp.) | Mistakes: wrong winner was A (exp.) | Verdict SUPPORTS (exp. = gold rate) |
|---|---|---|---|---|
| gemini | 0.510 [0.44, 0.58], p=0.832 (102/200) | 0.505 [0.44, 0.57], p=0.053 (101/200) (exp. 0.575) | 0.294 [0.17, 0.46], p=0.164 (10/34) (exp. 0.425) | 0.455 [0.39, 0.52], p=0.229 (91/200) |
| gpt_oss | 0.505 [0.44, 0.57], p=0.944 (101/200) | 0.480 [0.41, 0.55], p=0.008 (96/200) (exp. 0.575) | 0.306 [0.20, 0.45], p=0.111 (15/49) (exp. 0.425) | 0.375 [0.31, 0.44], p=0.000 (75/200) |
| qwen | 0.490 [0.42, 0.56], p=0.832 (98/200) | 0.435 [0.37, 0.50], p=0.000 (87/200) (exp. 0.575) | 0.132 [0.06, 0.27], p=0.000 (5/38) (exp. 0.425) | 0.415 [0.35, 0.48], p=0.019 (83/200) |
