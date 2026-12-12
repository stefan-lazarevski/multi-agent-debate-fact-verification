# Baselines on the rewritten versions of the first 10 claims

| System | n | Accuracy | Macro F1 | F1 SUPPORTS | F1 REFUTES | Invalid |
|---|---|---|---|---|---|---|
| B1_gemini | 40 | 0.750 | 0.740 | 0.688 | 0.792 | 0 |
| B2_gemini | 40 | 0.975 | 0.975 | 0.976 | 0.974 | 0 |
| B1_gpt_oss | 40 | 0.750 | 0.733 | 0.667 | 0.800 | 0 |
| B2_gpt_oss | 40 | 0.925 | 0.925 | 0.923 | 0.927 | 0 |
| B1_qwen | 40 | 0.925 | 0.925 | 0.923 | 0.927 | 0 |
| B2_qwen | 40 | 0.975 | 0.975 | 0.976 | 0.974 | 0 |
| B3_no_fever | 40 | 0.950 | 0.950 | 0.952 | 0.947 | 0 |
| B3_with_fever | 40 | 0.975 | 0.975 | 0.976 | 0.974 | 0 |
