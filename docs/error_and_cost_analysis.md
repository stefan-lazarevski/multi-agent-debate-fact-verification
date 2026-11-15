# Error and cost analysis

Two analyses of the finished run that need no new API calls. Code: `src/evaluation/errors.py`,
`scripts/analyze_errors.py` and `scripts/analyze_cost.py`; results in
`results/n{N}/error_analysis.md` and `results/n{N}/cost_analysis.md`.

## Error analysis

### What we count

With two labels there are only two kinds of mistakes:

- **False SUPPORTS:** the gold label is REFUTES but the system said SUPPORTS. The system was
  too trusting.
- **False REFUTES:** the gold label is SUPPORTS but the system said REFUTES. The system was too
  strict.

For every system we count both kinds. Judges and the jury give one verdict per debate (two per
claim), the baselines one per claim.

We also compare every model as a **debate judge** with the **same model alone with the evidence
(B2)**: each debate is paired with the B2 answer of that model on the same claim, and we count
the debates where only one of the two was right. This shows what the debate changes for the same
model.

Finally, the **hard claims** are the claims where at least one system that saw the evidence was
wrong (B1 is left out, it never saw the evidence). We read all of them by hand.

### What we found on 100 claims

- **All 28 wrong verdicts of the judges are false REFUTES; there is not a single false
  SUPPORTS.** The single models with evidence (B2) make mostly the opposite mistake: Qwen 5 of 6
  and Gemini 2 of 4 of their errors are false SUPPORTS.
- So the debate **changes the kind of error**. It fixes the too-trusting mistakes of B2 (Qwen as
  a judge is right in 10 debates where Qwen alone said a false SUPPORTS), but it adds new
  too-strict mistakes (7 debates where Qwen alone was right and Qwen as a judge said a false
  REFUTES). In total the accuracy stays about the same.
- The judges' errors fall on only **8 claims**, all with the gold label SUPPORTS.

### Why the judges were wrong: the 8 claims

In 7 of the 8 claims the debater who argued the wrong side (REFUTED) won with the same kind of
argument: **"the evidence does not explicitly say this"**. The judges then answer REFUTES,
because our task has only two answers and "not proven" ends up as "refuted". We sorted the
claims into three groups:

| Group | Claim | What the evidence says | Winning wrong-side argument |
|---|---|---|---|
| Gold label probably wrong | Islamabad has fifteen universities. | "home to sixteen universities" | 16 is not 15. All systems with evidence, including both NLI models, said REFUTES. |
| Claim more specific than the evidence | UNESCO's City of Literature program was launched in May of 2004. | launched in 2004 | The month is not given. |
| | Rupert Murdoch is the Chairman of News Corporation. | Murdoch "had" control as Chairman; the company later split | Past tense, and the company no longer exists in that form. |
| | Humphrey Bogart does acting. | an actor who died in 1957 | Present tense: he cannot act now. |
| Needs a small inference | Sausage Party was directed by two men. | two named directors, gender of one not stated | The gender of Conrad Vernon is not in the evidence. |
| | Parkinson's disease has afflicted Davis Phinney. | Phinney is listed among people with "parkinsonism" | Parkinsonism is not the same as Parkinson's disease. |
| | Quay had its first public showing at a nonprofit movie theater. | it premiered at Film Forum, a nonprofit theater | A premiere is not necessarily the first public showing. |
| | A.J. Styles is a heavyweight. | he won several "Heavyweight" championships | Winning such a title does not state his weight class. |

Several of these arguments are reasonable on their own (the month, the tense, parkinsonism), so
part of these "errors" are disagreements with the FEVER annotators about how literally a claim
must be supported. FEVER's third label, NOT ENOUGH INFO, was made for exactly these cases; we
left it out of the design (debate needs one side to be right), and this analysis shows the price:
without NEI, a clever debater can turn "not enough info" into "refuted".

## Cost analysis

### What we count

For every system, per claim: the number of API calls, the mean number of tokens (prompt and
answer, including gpt-oss's reasoning tokens and judge retries) and the accuracy.

- B1 and B2: one call.
- B3: runs locally, no API calls.
- One debate judged by one judge: 6 turns + 1 judge call = 7 calls.
- One debate judged by the jury of three: 6 + 3 = 9 calls.

Our experiment runs every claim twice (side swap) with all three judges, so it costs
2 × (6 + 3) = 18 calls per claim; the side swap is there to measure bias, a system used in
practice would run one debate.

### What we found on 100 claims

A debate costs about 7 calls and about **6,400 tokens**, while B2 needs one call and 130–230
tokens, so a debate uses roughly **30–50 times more tokens** for about the same accuracy
(94–96.5% against 94–98%). On the free tiers this is the difference between a run of minutes and
a run of several days (gpt-oss on Groq allows 200,000 tokens per day).
