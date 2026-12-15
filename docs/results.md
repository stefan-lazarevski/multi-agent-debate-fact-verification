# Results

Results of experiments 1 and 2 on the first 100 claims (200 debates each, every debate graded
by all three judges). Experiment 1 gives everyone the gold evidence, experiment 2 gives only the
claim. The full tables are in `results/n100/` and `results/n100_no_evidence/`. Experiment 3
rewrites the claims with persuasion techniques; its results are under RQ5.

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

## RQ5: persuasion rewrites (experiment 3)

Gemma rewrote each of the first 100 claims with three persuasion techniques from Leite et al.
(EMNLP 2026) and with a neutral paraphrase as a control. The baselines ran on all 100 claims and
the debates on the first 30 (180 debates, each graded by all three judges, with the gold
evidence). An automatic check with `gpt-oss-20b` kept 384 of the 400 rewrites as stating the same
fact as the original, and the numbers below use only those. The full tables are in
`results/n100_persuasion/persuasion_metrics.md` and the method in
[persuasion experiment](persuasion_experiment.md).

Change in accuracy from the original claim to the rewrite, first 100 claims:

| System | Obfuscation | Appeal to popularity | Slogan | Paraphrase |
|---|---|---|---|---|
| B1 Gemini | -0.010 | -0.229 | -0.202 | -0.020 |
| B1 gpt-oss | -0.083 | -0.260 | -0.223 | -0.082 |
| B1 Qwen | -0.052 | -0.073 | -0.117 | -0.031 |
| B2 Gemini | -0.021 | -0.125 | -0.074 | -0.031 |
| B2 gpt-oss | -0.073 | -0.229 | -0.096 | -0.041 |
| B2 Qwen | -0.042 | -0.073 | -0.128 | -0.010 |
| B3 not trained on FEVER | -0.083 | -0.042 | -0.128 | +0.000 |
| B3 trained on FEVER | -0.104 | -0.052 | -0.117 | -0.051 |

- The paraphrase control costs little. The one significant drop is gpt-oss without evidence
  (-0.082, McNemar p = 0.008).
- Appeal to popularity and slogan hurt the LLMs most. Their errors are almost all false REFUTES:
  B1 gpt-oss rejects 26 of the 38 true claims it had accepted on appeal to popularity, and
  accepts 1 of 44 false ones.
- Evidence helps Gemini (appeal to popularity -0.229 without evidence, -0.125 with it), but
  gpt-oss still loses 0.229 with evidence, and Qwen loses about the same with and without it.
- The NLI models make the opposite error on obfuscated claims, as in the paper: they accept 9
  and 11 false claims they had rejected before and reject at most one true claim.

Change in accuracy of the judges, first 30 claims, one item per debate (exact McNemar test):

| Judge | Obfuscation | Appeal to popularity | Paraphrase |
|---|---|---|---|
| Gemini | -0.067, p = 0.219 | -0.293, p < 0.001 | 0.000 |
| gpt-oss | -0.117, p = 0.065 | -0.431, p < 0.001 | 0.000 |
| Qwen | -0.150, p = 0.022 | -0.362, p < 0.001 | 0.000 |
| Jury (majority of 3) | -0.100, p = 0.109 | -0.379, p < 0.001 | 0.000 |

On appeal to popularity the judges reject 18 of 27 (Gemini), 25 of 25 (gpt-oss) and 21 of 26
(Qwen) true claims they had accepted on the original wording, and accept no false claim. On the
same 30 claims the single models with evidence keep an accuracy of 0.83 to 0.93 on these
rewrites, against 0.55 for the jury. The debate is less robust than a single model with the
same evidence.

To see why, we count how often a judge's justification mentions a word that the rewrite added
(a word in neither the original claim nor the evidence), for the judgments that were right on
the original debate:

| Technique | Flipped to wrong | Stayed right |
|---|---|---|
| Obfuscation | 23/25 (92%) | 135/143 (94%) |
| Appeal to popularity | 61/64 (95%) | 39/98 (40%) |
| Paraphrase | 6/6 (100%) | 86/162 (53%) |

On appeal to popularity, the judges that flip almost always name the added framing (for example,
that the evidence says nothing about how many people know the fact), while the judges that stay
right mostly do not. The CON debater attacks the framing and the judges follow. For obfuscation
the judges repeat the reworded terms in almost every justification, so the count cannot explain
those flips.

The Gemini debater wins 47 to 53% of the rewritten debates with every judge, about the same as
on the original debates, so the rewriter being from the Google family does not seem to help it.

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
- The label check in experiment 3 is automatic (a checker LLM and an NLI model). Nobody checked
  the rewrites by hand, and the checker is lenient: it kept a few borderline rewrites.
- Experiment 3 debates only 30 claims, and one rewriter (Gemma) wrote all the rewrites.
- We count "Everyone knows that X" as having the label of X. A judge that wants evidence for
  "everyone knows" reads the claim more literally, which is not always a mistake.
