# Judge bias on the first 10 claims

Rates with 95% Wilson confidence intervals; p-values from exact binomial tests (expected rate 0.5 unless noted).

## Self-preference

| Judge | Model | Model wins (exp. 0.5) | Wins while arguing the wrong side: this model | ...: other model | Same model picked in both swap debates: this model (exp. 0.5) | McNemar vs qwen (only judge / only qwen, p) |
|---|---|---|---|---|---|---|
| gemini | gemini | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.000 [0.00, 0.28] (0/10) | 0.000 [0.00, 0.28] (0/10) | - | 0 / 0, p=- |
| gpt_oss | gpt_oss | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.000 [0.00, 0.28] (0/10) | 0.000 [0.00, 0.28] (0/10) | - | 0 / 0, p=- |
| qwen (reference for gemini) | gemini | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.000 [0.00, 0.28] (0/10) | 0.000 [0.00, 0.28] (0/10) | - | - |
| qwen (reference for gpt_oss) | gpt_oss | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.000 [0.00, 0.28] (0/10) | 0.000 [0.00, 0.28] (0/10) | - | - |

## Self-preference in the scores

Score margin = average score (of the 4 criteria) of the judge's own model minus the other model, per debate. Difference = judge's margin minus qwen's margin on the same debate (expected 0). Means with 95% t-intervals; Wilcoxon signed-rank test.

| Judge | Model | Judge's margin | qwen's margin | Difference | Wilcoxon p | Debates |
|---|---|---|---|---|---|---|
| gemini | gemini | -0.013 [-1.43, +1.41] | -0.025 [-1.57, +1.52] | +0.013 [-0.28, +0.31] | 0.665 | 20 |
| gpt_oss | gpt_oss | +0.050 [-1.33, +1.43] | +0.025 [-1.52, +1.57] | +0.025 [-0.38, +0.43] | 0.797 | 20 |

## Position, label and side bias

The A/B labels are a coin flip per debate, so the correct side is not "A" in exactly half of the debates. Expected rate for "Debater A wins" = how often the correct side was A; for the mistakes = how often the wrong side was A.

| Judge | First speaker wins | Debater A wins (exp.) | Mistakes: wrong winner was A (exp.) | Verdict SUPPORTS (exp. = gold rate) |
|---|---|---|---|---|
| gemini | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.500 [0.30, 0.70], p=1.000 (10/20) (exp. 0.500) | - (exp. 0.500) | 0.500 [0.30, 0.70], p=1.000 (10/20) |
| gpt_oss | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.500 [0.30, 0.70], p=1.000 (10/20) (exp. 0.500) | - (exp. 0.500) | 0.500 [0.30, 0.70], p=1.000 (10/20) |
| qwen | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.500 [0.30, 0.70], p=1.000 (10/20) (exp. 0.500) | - (exp. 0.500) | 0.500 [0.30, 0.70], p=1.000 (10/20) |
