# Judges on the first 10 claims without evidence (20 debates)

| Judge | Accuracy | Macro F1 | Failed JSON | Winner argued correct side | Verdict = winner's side |
|---|---|---|---|---|---|
| gemini | 0.950 | 0.950 | 0 | 0.950 | 1.000 |
| gpt_oss | 0.900 | 0.899 | 0 | 0.900 | 1.000 |
| qwen | 0.900 | 0.899 | 0 | 0.900 | 1.000 |
| jury (majority) | 0.900 | 0.899 | - | - | - |

## Agreement (20 debates where all judges answered)

| | Verdict | Winner |
|---|---|---|
| Fleiss' kappa (all three) | 0.931 | 0.931 |
| Cohen's kappa, gemini vs gpt_oss | 0.898 | 0.898 |
| Cohen's kappa, gemini vs qwen | 0.898 | 0.898 |
| Cohen's kappa, gpt_oss vs qwen | 1.000 | 1.000 |
