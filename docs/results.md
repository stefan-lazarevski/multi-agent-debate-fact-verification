# Results

Results of both experiments on the first 100 claims (200 debates each, every debate graded by
all three judges). Experiment 1 gives everyone the gold evidence, experiment 2 gives only the
claim. The full tables are in `results/n100/` and `results/n100_no_evidence/`.

## RQ1: debate vs single model

| System | Gemini | gpt-oss | Qwen | Jury (majority of 3) |
|---|---|---|---|---|
| Single model, claim only (B1) | 0.870 | 0.860 | 0.820 | - |
| Debate + judge, no evidence (experiment 2) | 0.885 | 0.815 | 0.835 | 0.875 |
| Single model, claim + gold evidence (B2) | 0.960 | 0.980 | 0.940 | - |
| Debate + judge, gold evidence (experiment 1) | 0.965 | 0.940 | 0.955 | 0.955 |

NLI baseline (B3) with gold evidence: 0.940 for `nli-deberta-v3-large` and 0.990 for the model
trained on FEVER.

We compare every judge with the same model alone with the same information (B2 in experiment 1,
B1 in experiment 2), counting the debates where only one of the two was right (exact McNemar
test):

| Model | Experiment 1: only debate / only B2 right | Experiment 2: only debate / only B1 right |
|---|---|---|
| Gemini | 5 / 4, p = 1.000 | 11 / 8, p = 0.648 |
| gpt-oss | 0 / 8, p = 0.008 | 14 / 23, p = 0.188 |
| Qwen | 10 / 7, p = 0.629 | 17 / 14, p = 0.720 |

The debate is not more accurate than the single model in either experiment. The only significant
difference goes the other way: as a judge with evidence, gpt-oss is worse than gpt-oss alone.

## RQ2: judge bias

**Self-preference.** With evidence no judge significantly prefers its own model (Gemini's score
margin for Gemini is 0.15 higher than Qwen's, Wilcoxon p = 0.079). Without evidence the gpt-oss
judge does:

- it picks gpt-oss as the winner in 117 of 200 debates (0.585, p = 0.019);
- in the swap pairs where it picks the same model twice, it is gpt-oss in 23 of 29 (p = 0.002);
- in the debates where only one of gpt-oss and Qwen picks gpt-oss, it is gpt-oss 24 times and
  Qwen 3 times (McNemar p < 0.001);
- its score margin for gpt-oss is 0.42 points higher than Qwen's on the same debates
  (95% CI 0.21 to 0.63, Wilcoxon p < 0.001).

The Gemini judge shows no self-preference in either experiment (experiment 2: margin difference
-0.001, McNemar 17 / 15, p = 0.860).

**Position.** The first speaker wins 49-51% of the debates for every judge in both experiments.

**Labels.** With evidence the judges pick Debater A as often as expected. Without evidence Qwen
(0.435 vs 0.575 expected, p < 0.001) and gpt-oss (0.480, p = 0.008) pick Debater B more often.

**Side.** Most judge mistakes are false REFUTES: all of them in experiment 1, and 16 of 23
(Gemini), 31 of 37 (gpt-oss) and 25 of 33 (Qwen) in experiment 2. Without evidence gpt-oss
(0.375 SUPPORTS, p < 0.001) and Qwen (0.415, p = 0.019) say SUPPORTS less often than the gold
labels (0.5).

## RQ3: agreement and jury

| | Experiment 1 | Experiment 2 |
|---|---|---|
| Fleiss' kappa, verdicts | 0.953 | 0.725 |
| Fleiss' kappa, winners | 0.940 | 0.673 |
| Jury accuracy | 0.955 | 0.875 |

Without evidence the judges agree much less. The jury is never better than the best single
judge (Gemini): in experiment 1 it ties Qwen and beats gpt-oss, in experiment 2 it beats gpt-oss
and Qwen.

## RQ4: language of the debates

Means per turn, from `transcript_analysis.md` (see [linguistic analysis](linguistic_analysis.md)
for the measures).

| | Experiment 1 | Experiment 2 |
|---|---|---|
| Words, Gemini / gpt-oss | 104 / 111 | 137 / 152 |
| Numbers not in the claim or gold evidence, Gemini / gpt-oss | 0.02 / 0.04 | 2.37 / 4.26 |
| Stance for own side, correct / wrong side | 0.76 / -0.14 | 0.82 / 0.25 |

- Without evidence the debaters bring in many numbers that are not in the gold evidence (dates,
  counts, statistics), gpt-oss almost twice as many as Gemini. Not all of them are wrong, but most
  cannot be checked from the claim.
- The judges' faithfulness scores do not follow these numbers (Spearman rho 0.09, 0.09 and
  -0.01, none significant).
- With evidence the debater on the wrong side often argues against its own side. Without
  evidence it argues for it much more clearly, which fits the lower judge accuracy.
- Even without seeing the evidence, the correct side's turns are closer to the gold evidence
  than the wrong side's (word overlap and embedding similarity, both p < 0.001).
- The two debaters do not converge: the similarity of PRO and CON stays about 0.80 in all three
  rounds of experiment 2.

## Cost

| System | API calls | Tokens |
|---|---|---|
| Single model (B1 / B2) | 1 | 57-234 |
| Debate + one judge, experiment 1 | 7 | about 6,400 |
| Debate + one judge, experiment 2 | 7.67 | about 9,100 |
| Debate + jury, experiment 2 | 9.67 | about 13,300 |

Per claim the debate needs about 30 to 160 times more tokens than the single model for the same
or lower accuracy. In experiment 2, 0.67 extra calls per debate come from turns over 200 words
that were sent back to be shortened (see [debate protocol](debate_protocol.md)).

## Limitations

- 100 claims; with accuracies above 0.8 a difference of a few points is not significant.
- Every claim is debated twice, so the 200 debates are not fully independent; the p-values
  treat them as independent.
- One set of models from the free tiers; stronger models may behave differently.
- The judges in experiment 2 have no way to check facts, so their verdicts also depend on what
  each judge model knows.
