# Cost vs accuracy on the first 100 claims without evidence

Mean per claim for the baselines and per debate for the debate systems (our experiment runs every claim twice, with the sides swapped).

| System | API calls | Tokens | Accuracy |
|---|---|---|---|
| B1_gemini | 1 | 57 | 0.870 |
| B2_gemini | 1 | 131 | 0.960 |
| B1_gpt_oss | 1 | 168 | 0.860 |
| B2_gpt_oss | 1 | 234 | 0.980 |
| B1_qwen | 1 | 62 | 0.820 |
| B2_qwen | 1 | 144 | 0.940 |
| B3_no_fever | 0 | 0 | 0.940 |
| B3_with_fever | 0 | 0 | 0.990 |
| debate + judge gemini | 7.67 | 9103 | 0.885 |
| debate + judge gpt_oss | 7.67 | 9084 | 0.815 |
| debate + judge qwen | 7.67 | 9179 | 0.835 |
| debate + jury of 3 | 9.67 | 13287 | 0.875 |
