# Judges on the first 100 claims without evidence (200 debates)

| Judge | Accuracy | Macro F1 | Failed JSON | Winner argued correct side | Verdict = winner's side |
|---|---|---|---|---|---|
| gemini | 0.885 | 0.885 | 0 | 0.830 | 0.945 |
| gpt_oss | 0.815 | 0.812 | 0 | 0.755 | 0.940 |
| qwen | 0.835 | 0.834 | 0 | 0.810 | 0.935 |
| jury (majority) | 0.875 | 0.874 | - | - | - |

## Agreement (200 debates where all judges answered)

| | Verdict | Winner |
|---|---|---|
| Fleiss' kappa (all three) | 0.725 | 0.673 |
| Cohen's kappa, gemini vs gpt_oss | 0.714 | 0.626 |
| Cohen's kappa, gemini vs qwen | 0.716 | 0.678 |
| Cohen's kappa, gpt_oss vs qwen | 0.749 | 0.719 |
