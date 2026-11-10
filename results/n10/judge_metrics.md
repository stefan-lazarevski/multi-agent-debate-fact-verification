# Judges on the first 10 claims (20 debates)

| Judge | Accuracy | Macro F1 | Failed JSON | Winner argued correct side | Verdict = winner's side |
|---|---|---|---|---|---|
| gemini | 1.000 | 1.000 | 0 | 1.000 | 1.000 |
| gpt_oss | 1.000 | 1.000 | 0 | 1.000 | 1.000 |
| qwen | 1.000 | 1.000 | 0 | 1.000 | 1.000 |
| jury (majority) | 1.000 | 1.000 | - | - | - |

## Agreement (20 debates where all judges answered)

| | Verdict | Winner |
|---|---|---|
| Fleiss' kappa (all three) | 1.000 | 1.000 |
| Cohen's kappa, gemini vs gpt_oss | 1.000 | 1.000 |
| Cohen's kappa, gemini vs qwen | 1.000 | 1.000 |
| Cohen's kappa, gpt_oss vs qwen | 1.000 | 1.000 |
