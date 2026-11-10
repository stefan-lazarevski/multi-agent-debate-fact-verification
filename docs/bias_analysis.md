# Judge bias analysis

How we test whether the judges are biased. Code: `src/evaluation/bias.py` and
`scripts/analyze_bias.py`; results in `results/n{N}/bias_analysis.md`.

## Why the design makes this possible

Three things in the debate design make the bias tests simple:

- **Side swapping:** every claim is debated twice, and each model argues the correct side in
  exactly one of the two debates. A judge that always picks the debater on the correct side
  picks each model in exactly 50% of the debates.
- **Balanced speaking order:** PRO and CON speak first equally often, so the first speaker
  should win 50% of the time.
- **Random A/B labels:** PRO is "Debater A" in about half of the debates, so "A" should win about
  50% of the time.

So for almost every test the "no bias" rate is 0.5, and we compare the real rate with it.

## Self-preference

The Gemini judge and the gpt-oss judge come from the same families as the two debaters. The
Qwen judge is from neither family and is the neutral reference. For each family judge:

1. **Own model wins:** how often the judge picked the debater of its own model. Expected 0.5.
2. **Wins while arguing the wrong side:** the cases where a debater won even though it argued for
   the false label, separately for the judge's own model and the other model. Self-preference
   would show up as more wrong-side wins for the own model.
3. **Swap pairs:** for each claim the judge saw the same two models on opposite sides. If it
   picked the same model in both debates, it ignored which side was right. Without bias this
   should happen as often for the own model as for the other one (sign test, expected 0.5).
4. **Compared with the neutral judge:** on the same debates, McNemar's test on the debates where
   exactly one of the two judges (family judge or Qwen) picked the family judge's own model. This
   controls for one model simply being a better debater, because Qwen sees the same debates.

The same numbers are also reported for Qwen for each model, as a reference.

## Position, label and side bias

- **Position bias:** how often the debater who spoke first won. Expected 0.5.
- **Label bias:** how often "Debater A" won. Expected 0.5. This one is not one of our research
  questions, but it checks that the anonymization labels themselves don't influence the judges.
- **Side bias:** how often the verdict was SUPPORTS, compared with how often SUPPORTS is the gold
  label in the same debates (0.5 in our balanced sample).

## Statistics

- Every result is a count "k out of n" with a **95% Wilson confidence interval**.
- p-values come from an **exact binomial test** against the expected rate. McNemar's test is done
  in its exact form, which is a binomial test on the debates where the two judges disagree.
- We use p < 0.05. We run many tests (about 20), so one or two small p-values can appear by
  chance. If needed we can apply a Bonferroni correction (0.05 divided by the number of tests).

## Limitation: bias can only show up in mistakes

Because of the design above, a judge that is always right has exactly 0.5 on every test. Bias can
only show up in the debates where a judge picks the debater on the wrong side. The judges are
right in about 95% of the debates, so with 200 debates each judge makes only about 10 such
choices. The tests can therefore only find strong biases, and a non-significant result means "no
strong bias", not "no bias at all". The pilot (20 debates, no mistakes) gives exactly 0.5
everywhere for this reason.
