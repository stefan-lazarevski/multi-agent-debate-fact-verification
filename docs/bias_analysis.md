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
- **Random A/B labels:** PRO is "Debater A" in about half of the debates. The labels are a coin
  flip per debate (not exactly balanced like the speaking order), so the label test needs its own
  expected rate, see below.

So for most tests the "no bias" rate is 0.5, and we compare the real rate with it.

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

### Self-preference in the scores (extra test)

The tests above only use the winner. The judges also score both debaters from 1 to 5 on four
criteria, and these scores can show a preference even when the judge picks the correct winner
(for example a judge that gives its own model a 3 instead of a 2 when it loses). This test is an
addition to the original plan, because the winner-based tests are not very sensitive (see the
limitation below).

For every debate:

1. **Score margin** = average of the four scores of the judge's own model minus the average
   of the other model. It is around +3 when the own model argued the correct side and around -3
   when it argued the wrong side.
2. The neutral judge (Qwen) scores the same debate, so we compute its margin for the same model.
3. **Difference** = family judge's margin minus Qwen's margin. Which side was correct and how well
   each model really argued affect both judges in the same way, so they cancel out. Without
   self-preference the differences are centered around 0.

We report the mean difference with a 95% confidence interval (t distribution) and a **Wilcoxon
signed-rank test**, a paired test that does not assume normally distributed differences.
Debates where both judges gave the same margin (difference 0) are left out of the Wilcoxon test.

This test uses every debate, not only the judge's mistakes. In a test with made-up data, a judge
that always picks the correct winner but gives its own model one extra point when it loses is
found with p < 0.001, while the winner-based tests see nothing.

A difference can also mean that the two judges simply use the scale differently for one of the
models, so it shows a preference relative to the neutral judge, not proof of bias on its own.

## Position, label and side bias

- **Position bias:** how often the debater who spoke first won. Expected 0.5.
- **Label bias:** how often "Debater A" won. This one is not one of our research questions, but it
  checks that the anonymization labels themselves don't influence the judges. Because the labels
  are a coin flip, the correct side is not "A" in exactly half of the debates (in the 100-claim
  run it was 115 of 200). A judge that ignores the labels and always picks the correct side then
  picks "A" in 57.5% of the debates, so the expected rate is **how often the correct side was
  "A"**, not 0.5. Our first version compared with 0.5 and showed a "significant" preference for
  A for all three judges, which was only this effect.
  The more sensitive check looks only at the judge's mistakes: without label bias, the wrongly
  chosen debater is "A" as often as the wrong side is "A" in general.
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
everywhere for this reason. The score-based test above was added for this reason, because it
uses all debates.
