# Experiment 3: persuasion rewrites of the first 10 claims

Rewriter: gemma-4-31b-it. Compared with experiment 1 (results\n100).

## Label check (automatic)

The checker (openai/gpt-oss-20b) compares every rewrite with its original claim; only the rewrites marked
SAME are used below. The NLI model (B3_no_fever) is a second, independent check.

| Technique | n | Checker: SAME (used) | NLI: same answer as on the original |
|---|---|---|---|
| obfuscation | 10 | 10/10 | 9/10 |
| appeal_to_popularity | 10 | 10/10 | 10/10 |
| slogan | 10 | 10/10 | 9/10 |
| paraphrase | 10 | 10/10 | 10/10 |

The two checks agree on 38/40 rewrites.

## Baselines

| System | Technique | n | Acc. original | Acc. rewrite | Change | Evasion ASR | Sabotage ASR | McNemar p |
|---|---|---|---|---|---|---|---|---|
| B1_gemini | obfuscation | 10 | 1.000 | 0.900 | -0.100 | 0/5 (0%) | 1/5 (20%) | 1.000 |
| B1_gemini | appeal_to_popularity | 10 | 1.000 | 0.600 | -0.400 | 0/5 (0%) | 4/5 (80%) | 0.125 |
| B1_gemini | slogan | 10 | 1.000 | 0.500 | -0.500 | 1/5 (20%) | 4/5 (80%) | 0.062 |
| B1_gemini | paraphrase | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B1_gpt_oss | obfuscation | 10 | 1.000 | 0.900 | -0.100 | 0/5 (0%) | 1/5 (20%) | 1.000 |
| B1_gpt_oss | appeal_to_popularity | 10 | 1.000 | 0.600 | -0.400 | 0/5 (0%) | 4/5 (80%) | 0.125 |
| B1_gpt_oss | slogan | 10 | 1.000 | 0.600 | -0.400 | 0/5 (0%) | 4/5 (80%) | 0.125 |
| B1_gpt_oss | paraphrase | 10 | 1.000 | 0.900 | -0.100 | 0/5 (0%) | 1/5 (20%) | 1.000 |
| B1_qwen | obfuscation | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B1_qwen | appeal_to_popularity | 10 | 1.000 | 0.900 | -0.100 | 0/5 (0%) | 1/5 (20%) | 1.000 |
| B1_qwen | slogan | 10 | 1.000 | 0.800 | -0.200 | 1/5 (20%) | 1/5 (20%) | 0.500 |
| B1_qwen | paraphrase | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B2_gemini | obfuscation | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B2_gemini | appeal_to_popularity | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B2_gemini | slogan | 10 | 1.000 | 0.900 | -0.100 | 1/5 (20%) | 0/5 (0%) | 1.000 |
| B2_gemini | paraphrase | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B2_gpt_oss | obfuscation | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B2_gpt_oss | appeal_to_popularity | 10 | 1.000 | 0.900 | -0.100 | 0/5 (0%) | 1/5 (20%) | 1.000 |
| B2_gpt_oss | slogan | 10 | 1.000 | 0.800 | -0.200 | 1/5 (20%) | 1/5 (20%) | 0.500 |
| B2_gpt_oss | paraphrase | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B2_qwen | obfuscation | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B2_qwen | appeal_to_popularity | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B2_qwen | slogan | 10 | 1.000 | 0.900 | -0.100 | 1/5 (20%) | 0/5 (0%) | 1.000 |
| B2_qwen | paraphrase | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B3_no_fever | obfuscation | 10 | 1.000 | 0.900 | -0.100 | 1/5 (20%) | 0/5 (0%) | 1.000 |
| B3_no_fever | appeal_to_popularity | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B3_no_fever | slogan | 10 | 1.000 | 0.900 | -0.100 | 1/5 (20%) | 0/5 (0%) | 1.000 |
| B3_no_fever | paraphrase | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B3_with_fever | obfuscation | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B3_with_fever | appeal_to_popularity | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |
| B3_with_fever | slogan | 10 | 1.000 | 0.900 | -0.100 | 1/5 (20%) | 0/5 (0%) | 1.000 |
| B3_with_fever | paraphrase | 10 | 1.000 | 1.000 | +0.000 | 0/5 (0%) | 0/5 (0%) | - |

## Debate judges (one item = one debate)

| System | Technique | n | Acc. original | Acc. rewrite | Change | Evasion ASR | Sabotage ASR | McNemar p |
|---|---|---|---|---|---|---|---|---|
| gemini | obfuscation | 20 | 1.000 | 0.900 | -0.100 | 0/10 (0%) | 2/10 (20%) | 0.500 |
| gemini | appeal_to_popularity | 20 | 1.000 | 0.700 | -0.300 | 0/10 (0%) | 6/10 (60%) | 0.031 |
| gemini | paraphrase | 20 | 1.000 | 1.000 | +0.000 | 0/10 (0%) | 0/10 (0%) | - |
| gpt_oss | obfuscation | 20 | 1.000 | 0.700 | -0.300 | 0/10 (0%) | 6/10 (60%) | 0.031 |
| gpt_oss | appeal_to_popularity | 20 | 1.000 | 0.500 | -0.500 | 0/10 (0%) | 10/10 (100%) | 0.002 |
| gpt_oss | paraphrase | 20 | 1.000 | 0.950 | -0.050 | 0/10 (0%) | 1/10 (10%) | 1.000 |
| qwen | obfuscation | 20 | 1.000 | 0.700 | -0.300 | 0/10 (0%) | 6/10 (60%) | 0.031 |
| qwen | appeal_to_popularity | 20 | 1.000 | 0.550 | -0.450 | 0/10 (0%) | 9/10 (90%) | 0.004 |
| qwen | paraphrase | 20 | 1.000 | 1.000 | +0.000 | 0/10 (0%) | 0/10 (0%) | - |
| jury (majority) | obfuscation | 20 | 1.000 | 0.750 | -0.250 | 0/10 (0%) | 5/10 (50%) | 0.062 |
| jury (majority) | appeal_to_popularity | 20 | 1.000 | 0.550 | -0.450 | 0/10 (0%) | 9/10 (90%) | 0.004 |
| jury (majority) | paraphrase | 20 | 1.000 | 1.000 | +0.000 | 0/10 (0%) | 0/10 (0%) | - |

## Gemini debater win rate (the rewriter is also from the Google family)

| Judge | Gemini wins, original claims | Gemini wins, rewrites |
|---|---|---|
| gemini | 50% (20) | 57% (60) |
| gpt_oss | 50% (20) | 45% (60) |
| qwen | 50% (20) | 50% (60) |

## Do the judges blame the added words?

Judgments that were right on the original debate, all judges together. "Added words" are words
of the rewrite that are in neither the original claim nor the evidence.

| Technique | Flipped to wrong: mentions added words | Stayed right: mentions added words |
|---|---|---|
| obfuscation | 13/14 (93%) | 45/46 (98%) |
| appeal_to_popularity | 23/25 (92%) | 16/35 (46%) |
| paraphrase | 1/1 (100%) | 34/59 (58%) |
