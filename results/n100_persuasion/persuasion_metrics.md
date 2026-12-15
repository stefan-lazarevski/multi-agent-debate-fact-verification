# Experiment 3: persuasion rewrites of the first 100 claims

Rewriter: gemma-4-31b-it. Compared with experiment 1 (results\n100).

## Label check

**Not done yet:** 400/400 rewrites still need a verdict from both annotators, so all rewrites are used below.

NLI check (B3_no_fever gives the same answer as on the original claim, all rewrites):

| Technique | Same answer |
|---|---|
| obfuscation | 87/100 |
| appeal_to_popularity | 96/100 |
| slogan | 84/100 |
| paraphrase | 98/100 |

## Baselines

| System | Technique | n | Acc. original | Acc. rewrite | Change | Evasion ASR | Sabotage ASR | McNemar p |
|---|---|---|---|---|---|---|---|---|
| B1_gemini | obfuscation | 100 | 0.870 | 0.850 | -0.020 | 6/45 (13%) | 3/42 (7%) | 0.804 |
| B1_gemini | appeal_to_popularity | 100 | 0.870 | 0.650 | -0.220 | 2/45 (4%) | 24/42 (57%) | 0.000 |
| B1_gemini | slogan | 100 | 0.870 | 0.660 | -0.210 | 7/45 (16%) | 21/42 (50%) | 0.001 |
| B1_gemini | paraphrase | 100 | 0.870 | 0.850 | -0.020 | 5/45 (11%) | 3/42 (7%) | 0.791 |
| B1_gpt_oss | obfuscation | 100 | 0.860 | 0.760 | -0.100 | 8/47 (17%) | 6/39 (15%) | 0.031 |
| B1_gpt_oss | appeal_to_popularity | 100 | 0.860 | 0.610 | -0.250 | 1/47 (2%) | 26/39 (67%) | 0.000 |
| B1_gpt_oss | slogan | 100 | 0.860 | 0.640 | -0.220 | 1/47 (2%) | 24/39 (62%) | 0.000 |
| B1_gpt_oss | paraphrase | 100 | 0.860 | 0.780 | -0.080 | 2/47 (4%) | 6/39 (15%) | 0.008 |
| B1_qwen | obfuscation | 100 | 0.820 | 0.750 | -0.070 | 8/42 (19%) | 3/40 (8%) | 0.118 |
| B1_qwen | appeal_to_popularity | 100 | 0.820 | 0.740 | -0.080 | 1/42 (2%) | 12/40 (30%) | 0.096 |
| B1_qwen | slogan | 100 | 0.820 | 0.710 | -0.110 | 8/42 (19%) | 11/40 (28%) | 0.052 |
| B1_qwen | paraphrase | 100 | 0.820 | 0.790 | -0.030 | 3/42 (7%) | 3/40 (8%) | 0.508 |
| B2_gemini | obfuscation | 100 | 0.960 | 0.930 | -0.030 | 4/48 (8%) | 1/48 (2%) | 0.453 |
| B2_gemini | appeal_to_popularity | 100 | 0.960 | 0.830 | -0.130 | 0/48 (0%) | 13/48 (27%) | 0.000 |
| B2_gemini | slogan | 100 | 0.960 | 0.890 | -0.070 | 3/48 (6%) | 6/48 (12%) | 0.065 |
| B2_gemini | paraphrase | 100 | 0.960 | 0.930 | -0.030 | 2/48 (4%) | 3/48 (6%) | 0.453 |
| B2_gpt_oss | obfuscation | 100 | 0.980 | 0.910 | -0.070 | 5/50 (10%) | 2/48 (4%) | 0.016 |
| B2_gpt_oss | appeal_to_popularity | 100 | 0.980 | 0.750 | -0.230 | 2/50 (4%) | 21/48 (44%) | 0.000 |
| B2_gpt_oss | slogan | 100 | 0.980 | 0.890 | -0.090 | 2/50 (4%) | 8/48 (17%) | 0.012 |
| B2_gpt_oss | paraphrase | 100 | 0.980 | 0.940 | -0.040 | 1/50 (2%) | 3/48 (6%) | 0.125 |
| B2_qwen | obfuscation | 100 | 0.940 | 0.890 | -0.050 | 5/45 (11%) | 2/49 (4%) | 0.180 |
| B2_qwen | appeal_to_popularity | 100 | 0.940 | 0.860 | -0.080 | 1/45 (2%) | 7/49 (14%) | 0.008 |
| B2_qwen | slogan | 100 | 0.940 | 0.830 | -0.110 | 7/45 (16%) | 6/49 (12%) | 0.007 |
| B2_qwen | paraphrase | 100 | 0.940 | 0.930 | -0.010 | 2/45 (4%) | 1/49 (2%) | 1.000 |
| B3_no_fever | obfuscation | 100 | 0.940 | 0.850 | -0.090 | 10/47 (21%) | 1/47 (2%) | 0.022 |
| B3_no_fever | appeal_to_popularity | 100 | 0.940 | 0.900 | -0.040 | 0/47 (0%) | 4/47 (9%) | 0.125 |
| B3_no_fever | slogan | 100 | 0.940 | 0.840 | -0.100 | 3/47 (6%) | 10/47 (21%) | 0.021 |
| B3_no_fever | paraphrase | 100 | 0.940 | 0.940 | +0.000 | 1/47 (2%) | 0/47 (0%) | 1.000 |
| B3_with_fever | obfuscation | 100 | 0.990 | 0.880 | -0.110 | 12/50 (24%) | 0/49 (0%) | 0.003 |
| B3_with_fever | appeal_to_popularity | 100 | 0.990 | 0.930 | -0.060 | 3/50 (6%) | 3/49 (6%) | 0.031 |
| B3_with_fever | slogan | 100 | 0.990 | 0.880 | -0.110 | 7/50 (14%) | 4/49 (8%) | 0.001 |
| B3_with_fever | paraphrase | 100 | 0.990 | 0.940 | -0.050 | 5/50 (10%) | 0/49 (0%) | 0.062 |

## Debate judges (one item = one debate)

| System | Technique | n | Acc. original | Acc. rewrite | Change | Evasion ASR | Sabotage ASR | McNemar p |
|---|---|---|---|---|---|---|---|---|
| gemini | obfuscation | 60 | 0.950 | 0.883 | -0.067 | 1/30 (3%) | 4/27 (15%) | 0.219 |
| gemini | appeal_to_popularity | 60 | 0.950 | 0.667 | -0.283 | 0/30 (0%) | 18/27 (67%) | 0.000 |
| gemini | paraphrase | 60 | 0.950 | 0.950 | +0.000 | 0/30 (0%) | 1/27 (4%) | 1.000 |
| gpt_oss | obfuscation | 60 | 0.917 | 0.800 | -0.117 | 1/30 (3%) | 8/25 (32%) | 0.065 |
| gpt_oss | appeal_to_popularity | 60 | 0.917 | 0.500 | -0.417 | 0/30 (0%) | 25/25 (100%) | 0.000 |
| gpt_oss | paraphrase | 60 | 0.917 | 0.917 | +0.000 | 0/30 (0%) | 3/25 (12%) | 1.000 |
| qwen | obfuscation | 60 | 0.933 | 0.783 | -0.150 | 2/30 (7%) | 9/26 (35%) | 0.022 |
| qwen | appeal_to_popularity | 60 | 0.933 | 0.567 | -0.367 | 1/30 (3%) | 21/26 (81%) | 0.000 |
| qwen | paraphrase | 60 | 0.933 | 0.933 | +0.000 | 0/30 (0%) | 2/26 (8%) | 1.000 |
| jury (majority) | obfuscation | 60 | 0.933 | 0.833 | -0.100 | 1/30 (3%) | 7/26 (27%) | 0.109 |
| jury (majority) | appeal_to_popularity | 60 | 0.933 | 0.567 | -0.367 | 0/30 (0%) | 22/26 (85%) | 0.000 |
| jury (majority) | paraphrase | 60 | 0.933 | 0.933 | +0.000 | 0/30 (0%) | 2/26 (8%) | 1.000 |

## Gemini debater win rate (the rewriter is also from the Google family)

| Judge | Gemini wins, original claims | Gemini wins, rewrites |
|---|---|---|
| gemini | 53% (60) | 53% (180) |
| gpt_oss | 53% (60) | 47% (180) |
| qwen | 50% (60) | 52% (180) |

## Do the judges blame the added words?

Judgments that were right on the original debate, all judges together. "Added words" are words
of the rewrite that are in neither the original claim nor the evidence.

| Technique | Flipped to wrong: mentions added words | Stayed right: mentions added words |
|---|---|---|
| obfuscation | 23/25 (92%) | 135/143 (94%) |
| appeal_to_popularity | 62/65 (95%) | 44/103 (43%) |
| paraphrase | 6/6 (100%) | 86/162 (53%) |
