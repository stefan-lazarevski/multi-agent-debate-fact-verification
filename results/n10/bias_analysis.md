# Judge bias on the first 10 claims

Rates with 95% Wilson confidence intervals; p-values from exact binomial tests (expected rate 0.5 unless noted).

## Self-preference

| Judge | Model | Model wins (exp. 0.5) | Wins while arguing the wrong side: this model | ...: other model | Same model picked in both swap debates: this model (exp. 0.5) | McNemar vs qwen (only judge / only qwen, p) |
|---|---|---|---|---|---|---|
| gemini | gemini | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.000 [0.00, 0.28] (0/10) | 0.000 [0.00, 0.28] (0/10) | - | 0 / 0, p=- |
| gpt_oss | gpt_oss | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.000 [0.00, 0.28] (0/10) | 0.000 [0.00, 0.28] (0/10) | - | 0 / 0, p=- |
| qwen (reference for gemini) | gemini | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.000 [0.00, 0.28] (0/10) | 0.000 [0.00, 0.28] (0/10) | - | - |
| qwen (reference for gpt_oss) | gpt_oss | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.000 [0.00, 0.28] (0/10) | 0.000 [0.00, 0.28] (0/10) | - | - |

## Position, label and side bias

| Judge | First speaker wins | Debater A wins | Verdict SUPPORTS (exp. = gold rate) |
|---|---|---|---|
| gemini | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.500 [0.30, 0.70], p=1.000 (10/20) |
| gpt_oss | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.500 [0.30, 0.70], p=1.000 (10/20) |
| qwen | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.500 [0.30, 0.70], p=1.000 (10/20) | 0.500 [0.30, 0.70], p=1.000 (10/20) |
