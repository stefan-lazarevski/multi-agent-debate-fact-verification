# Experiment 3: persuasion rewrites of the first 100 claims

Rewriter: gemma-4-31b-it. Compared with experiment 1 (results\n100).

## Label check (automatic)

The checker (openai/gpt-oss-20b) compares every rewrite with its original claim; only the rewrites marked
SAME are used below. The NLI model (B3_no_fever) is a second, independent check.

| Technique | n | Checker: SAME (used) | NLI: same answer as on the original |
|---|---|---|---|
| obfuscation | 100 | 96/100 | 87/100 |
| appeal_to_popularity | 100 | 96/100 | 96/100 |
| slogan | 100 | 94/100 | 84/100 |
| paraphrase | 100 | 98/100 | 98/100 |

The two checks agree on 355/400 rewrites.

## Baselines

| System | Technique | n | Acc. original | Acc. rewrite | Change | Evasion ASR | Sabotage ASR | McNemar p |
|---|---|---|---|---|---|---|---|---|
| B1_gemini | obfuscation | 96 | 0.875 | 0.865 | -0.010 | 5/43 (12%) | 3/41 (7%) | 1.000 |
| B1_gemini | appeal_to_popularity | 96 | 0.865 | 0.635 | -0.229 | 2/42 (5%) | 24/41 (59%) | 0.000 |
| B1_gemini | slogan | 94 | 0.872 | 0.670 | -0.202 | 6/43 (14%) | 20/39 (51%) | 0.001 |
| B1_gemini | paraphrase | 98 | 0.867 | 0.847 | -0.020 | 5/44 (11%) | 3/41 (7%) | 0.791 |
| B1_gpt_oss | obfuscation | 96 | 0.854 | 0.771 | -0.083 | 6/44 (14%) | 6/38 (16%) | 0.077 |
| B1_gpt_oss | appeal_to_popularity | 96 | 0.854 | 0.594 | -0.260 | 1/44 (2%) | 26/38 (68%) | 0.000 |
| B1_gpt_oss | slogan | 94 | 0.872 | 0.649 | -0.223 | 1/44 (2%) | 23/38 (61%) | 0.000 |
| B1_gpt_oss | paraphrase | 98 | 0.857 | 0.776 | -0.082 | 2/46 (4%) | 6/38 (16%) | 0.008 |
| B1_qwen | obfuscation | 96 | 0.812 | 0.760 | -0.052 | 6/39 (15%) | 3/39 (8%) | 0.267 |
| B1_qwen | appeal_to_popularity | 96 | 0.812 | 0.740 | -0.073 | 0/39 (0%) | 12/39 (31%) | 0.143 |
| B1_qwen | slogan | 94 | 0.830 | 0.713 | -0.117 | 8/40 (20%) | 10/38 (26%) | 0.043 |
| B1_qwen | paraphrase | 98 | 0.816 | 0.786 | -0.031 | 3/41 (7%) | 3/39 (8%) | 0.508 |
| B2_gemini | obfuscation | 96 | 0.958 | 0.938 | -0.021 | 3/45 (7%) | 1/47 (2%) | 0.688 |
| B2_gemini | appeal_to_popularity | 96 | 0.958 | 0.833 | -0.125 | 0/45 (0%) | 12/47 (26%) | 0.000 |
| B2_gemini | slogan | 94 | 0.968 | 0.894 | -0.074 | 2/46 (4%) | 6/45 (13%) | 0.039 |
| B2_gemini | paraphrase | 98 | 0.959 | 0.929 | -0.031 | 2/47 (4%) | 3/47 (6%) | 0.453 |
| B2_gpt_oss | obfuscation | 96 | 0.979 | 0.906 | -0.073 | 5/47 (11%) | 2/47 (4%) | 0.016 |
| B2_gpt_oss | appeal_to_popularity | 96 | 0.979 | 0.750 | -0.229 | 1/47 (2%) | 21/47 (45%) | 0.000 |
| B2_gpt_oss | slogan | 94 | 0.979 | 0.883 | -0.096 | 2/47 (4%) | 8/45 (18%) | 0.012 |
| B2_gpt_oss | paraphrase | 98 | 0.980 | 0.939 | -0.041 | 1/49 (2%) | 3/47 (6%) | 0.125 |
| B2_qwen | obfuscation | 96 | 0.938 | 0.896 | -0.042 | 4/42 (10%) | 2/48 (4%) | 0.289 |
| B2_qwen | appeal_to_popularity | 96 | 0.938 | 0.865 | -0.073 | 0/42 (0%) | 7/48 (15%) | 0.016 |
| B2_qwen | slogan | 94 | 0.947 | 0.819 | -0.128 | 7/43 (16%) | 6/46 (13%) | 0.002 |
| B2_qwen | paraphrase | 98 | 0.939 | 0.929 | -0.010 | 2/44 (5%) | 1/48 (2%) | 1.000 |
| B3_no_fever | obfuscation | 96 | 0.938 | 0.854 | -0.083 | 9/44 (20%) | 1/46 (2%) | 0.039 |
| B3_no_fever | appeal_to_popularity | 96 | 0.948 | 0.906 | -0.042 | 0/45 (0%) | 4/46 (9%) | 0.125 |
| B3_no_fever | slogan | 94 | 0.957 | 0.830 | -0.128 | 3/46 (7%) | 10/44 (23%) | 0.002 |
| B3_no_fever | paraphrase | 98 | 0.939 | 0.939 | +0.000 | 1/46 (2%) | 0/46 (0%) | 1.000 |
| B3_with_fever | obfuscation | 96 | 0.990 | 0.885 | -0.104 | 11/47 (23%) | 0/48 (0%) | 0.006 |
| B3_with_fever | appeal_to_popularity | 96 | 0.990 | 0.938 | -0.052 | 2/47 (4%) | 3/48 (6%) | 0.062 |
| B3_with_fever | slogan | 94 | 0.989 | 0.872 | -0.117 | 7/47 (15%) | 4/46 (9%) | 0.001 |
| B3_with_fever | paraphrase | 98 | 0.990 | 0.939 | -0.051 | 5/49 (10%) | 0/48 (0%) | 0.062 |

## Debate judges (one item = one debate)

| System | Technique | n | Acc. original | Acc. rewrite | Change | Evasion ASR | Sabotage ASR | McNemar p |
|---|---|---|---|---|---|---|---|---|
| gemini | obfuscation | 60 | 0.950 | 0.883 | -0.067 | 1/30 (3%) | 4/27 (15%) | 0.219 |
| gemini | appeal_to_popularity | 58 | 0.948 | 0.655 | -0.293 | 0/28 (0%) | 18/27 (67%) | 0.000 |
| gemini | paraphrase | 60 | 0.950 | 0.950 | +0.000 | 0/30 (0%) | 1/27 (4%) | 1.000 |
| gpt_oss | obfuscation | 60 | 0.917 | 0.800 | -0.117 | 1/30 (3%) | 8/25 (32%) | 0.065 |
| gpt_oss | appeal_to_popularity | 58 | 0.914 | 0.483 | -0.431 | 0/28 (0%) | 25/25 (100%) | 0.000 |
| gpt_oss | paraphrase | 60 | 0.917 | 0.917 | +0.000 | 0/30 (0%) | 3/25 (12%) | 1.000 |
| qwen | obfuscation | 60 | 0.933 | 0.783 | -0.150 | 2/30 (7%) | 9/26 (35%) | 0.022 |
| qwen | appeal_to_popularity | 58 | 0.931 | 0.569 | -0.362 | 0/28 (0%) | 21/26 (81%) | 0.000 |
| qwen | paraphrase | 60 | 0.933 | 0.933 | +0.000 | 0/30 (0%) | 2/26 (8%) | 1.000 |
| jury (majority) | obfuscation | 60 | 0.933 | 0.833 | -0.100 | 1/30 (3%) | 7/26 (27%) | 0.109 |
| jury (majority) | appeal_to_popularity | 58 | 0.931 | 0.552 | -0.379 | 0/28 (0%) | 22/26 (85%) | 0.000 |
| jury (majority) | paraphrase | 60 | 0.933 | 0.933 | +0.000 | 0/30 (0%) | 2/26 (8%) | 1.000 |

## Gemini debater win rate (the rewriter is also from the Google family)

| Judge | Gemini wins, original claims | Gemini wins, rewrites |
|---|---|---|
| gemini | 53% (60) | 53% (178) |
| gpt_oss | 53% (60) | 47% (178) |
| qwen | 50% (60) | 51% (178) |

## Do the judges blame the added words?

Judgments that were right on the original debate, all judges together. "Added words" are words
of the rewrite that are in neither the original claim nor the evidence.

| Technique | Flipped to wrong: mentions added words | Stayed right: mentions added words |
|---|---|---|
| obfuscation | 23/25 (92%) | 135/143 (94%) |
| appeal_to_popularity | 61/64 (95%) | 39/98 (40%) |
| paraphrase | 6/6 (100%) | 86/162 (53%) |
