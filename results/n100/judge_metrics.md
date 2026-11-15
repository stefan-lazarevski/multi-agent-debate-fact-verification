# Judges on the first 100 claims (200 debates)

| Judge | Accuracy | Macro F1 | Failed JSON | Winner argued correct side | Verdict = winner's side |
|---|---|---|---|---|---|
| gemini | 0.965 | 0.965 | 0 | 0.950 | 0.985 |
| gpt_oss | 0.940 | 0.940 | 0 | 0.930 | 0.990 |
| qwen | 0.955 | 0.955 | 0 | 0.950 | 0.995 |
| jury (majority) | 0.955 | 0.955 | - | - | - |

## Agreement (200 debates where all judges answered)

| | Verdict | Winner |
|---|---|---|
| Fleiss' kappa (all three) | 0.953 | 0.940 |
| Cohen's kappa, gemini vs gpt_oss | 0.950 | 0.940 |
| Cohen's kappa, gemini vs qwen | 0.960 | 0.940 |
| Cohen's kappa, gpt_oss vs qwen | 0.949 | 0.940 |
