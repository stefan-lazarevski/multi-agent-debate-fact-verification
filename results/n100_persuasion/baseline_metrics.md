# Baselines on the rewritten versions of the first 100 claims

| System | n | Accuracy | Macro F1 | F1 SUPPORTS | F1 REFUTES | Invalid |
|---|---|---|---|---|---|---|
| B1_gemini | 400 | 0.752 | 0.751 | 0.723 | 0.780 | 2 |
| B2_gemini | 400 | 0.895 | 0.895 | 0.891 | 0.899 | 0 |
| B1_gpt_oss | 400 | 0.698 | 0.684 | 0.618 | 0.749 | 0 |
| B2_gpt_oss | 400 | 0.873 | 0.872 | 0.862 | 0.882 | 0 |
| B1_qwen | 400 | 0.748 | 0.747 | 0.736 | 0.758 | 0 |
| B2_qwen | 400 | 0.877 | 0.877 | 0.880 | 0.875 | 0 |
| B3_no_fever | 400 | 0.882 | 0.882 | 0.883 | 0.882 | 0 |
| B3_with_fever | 400 | 0.907 | 0.907 | 0.911 | 0.903 | 0 |
