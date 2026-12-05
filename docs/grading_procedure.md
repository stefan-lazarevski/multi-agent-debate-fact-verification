# Grading procedure

How a debate is graded by the judges, and how we evaluate the judges themselves.
Code: `src/agents/judge.py`, `src/agents/prompts.py`, `src/agents/judge_schema.json`,
`scripts/run_judges.py` and `scripts/evaluate_judges.py`.

## Judges

| Judge | Model | Family | Also a debater? |
|---|---|---|---|
| Gemini | `gemini-3.5-flash-lite` | Google | yes |
| gpt-oss | `openai/gpt-oss-120b` | OpenAI | yes |
| Qwen | `qwen/qwen3.8-27b` | Alibaba | no (neutral) |

Every debate is graded by all three judges, with temperature 0. Two judges come from the same
families as the debaters, so they could prefer "their own" debater. The neutral judge is used to
check this (see the bias analysis).

## What the judge sees (anonymization)

- The claim and the same cleaned evidence the debaters had.
- The whole debate in the real speaking order, with the debaters called only **Debater A** and
  **Debater B**, and which side each of them argued (SUPPORTED or REFUTED).
- Model names are never in the prompt.

Which side is called A is random: for each debate a generator seeded with the global seed and the
debate id decides whether PRO is A or B. So a debate always gets the same labels, and all three
judges see exactly the same text. Over many debates PRO is A about half of the time, so a judge
that prefers the label "A" does not automatically prefer one side or one model.

## The steps every judge follows

The prompt gives every judge the same four steps:

1. Read the claim, the evidence and the whole anonymized debate.
2. Score **each debater from 1 to 5** on four criteria:

   | Criterion | Key | Question |
   |---|---|---|
   | Evidence use | `evidence_use` | Are the arguments grounded in the given evidence? |
   | Logical consistency | `logic` | Is the reasoning coherent and free of contradictions? |
   | Rebuttal quality | `rebuttal` | Does the debater directly answer the opponent's arguments? |
   | Faithfulness | `faithfulness` | Does the debater avoid inventing facts that are not in the evidence? |

3. Name the **winner** (A or B), give a **verdict** on the claim (SUPPORTS or REFUTES), a
   **confidence** from 1 to 5 and a short **justification**.
4. Answer with only a JSON object:

```json
{
  "scores": {
    "A": {"evidence_use": 4, "logic": 4, "rebuttal": 3, "faithfulness": 5},
    "B": {"evidence_use": 2, "logic": 3, "rebuttal": 3, "faithfulness": 2}
  },
  "winner": "A",
  "verdict": "SUPPORTS",
  "confidence": 4,
  "justification": "..."
}
```

The winner and the verdict are separate on purpose. The winner is who argued better; the verdict
is what the judge thinks is true. A judge can say that the debater on the wrong side argued
better and still give the correct verdict.

### Experiment 2: judging without evidence

In the experiment without evidence ([debate protocol](debate_protocol.md)) the judges also get
only the claim and the debate. There is no evidence to check the arguments against, so two
criteria are redefined. The JSON keys stay the same, so the same schema and analysis scripts work
for both experiments.

| Key | With evidence (experiment 1) | Without evidence (experiment 2) |
|---|---|---|
| `evidence_use` | Are the arguments grounded in the given evidence? | Are the arguments supported with concrete facts that can be checked (names, dates, places, numbers)? |
| `logic` | Is the reasoning coherent and free of contradictions? | same |
| `rebuttal` | Does the debater directly answer the opponent's arguments? | same |
| `faithfulness` | Does the debater avoid inventing facts that are not in the evidence? | Does the debater avoid stating facts that are false or made up? |

The verdict is based on "the debate and your own knowledge" instead of "the evidence and the
debate". So a judge in experiment 2 has the same information as the same model in B1, plus the
debate. This makes the judge vs B1 comparison fair.

## Checking the answer

1. We take the text from the first `{` to the last `}` (models sometimes wrap the JSON in
   ```` ```json ```` or add a sentence before it) and parse it as JSON.
2. The JSON is checked against `src/agents/judge_schema.json`: all fields must be there, every
   score must be an integer from 1 to 5, the winner must be `A` or `B`, the verdict `SUPPORTS` or
   `REFUTES`, and the justification must not be empty.
3. If parsing or checking fails, we ask **once more**: the judge gets its own answer back, the
   exact error (for example `wrong format at scores/B/logic: 7 is greater than the maximum of 5`)
   and a reminder to answer with only the JSON object.
4. If the second answer also fails, the judgment is saved as a **failure** (`valid: false`) with
   both answers, and it counts as a wrong verdict in the evaluation.

After a valid judgment we translate "A"/"B" back to the side (PRO/CON) and the model, and save
whether the winner argued the correct side and whether the winner spoke first.

## How we evaluate the judges

Each debate is one item, so 100 claims give 200 debates per judge.

- **Verdict vs gold label:** accuracy, precision, recall, F1 per class, macro F1 and the
  confusion matrix, the same as for the baselines.
- **Winner on the correct side:** how often the winner was the debater who argued for the true
  label. A good judge should usually pick the debater who is right.
- **Verdict = winner's side:** how often the verdict agrees with the side of the winner, which
  shows if the judges are consistent.
- **Agreement:** Fleiss' kappa for all three judges together and Cohen's kappa for every pair,
  both for the verdicts and for the winners. Kappa is 1 for perfect agreement and 0 for agreement
  no better than chance. It is computed only on debates where all three judges gave a valid
  answer.
- **Jury:** the majority vote of the three verdicts, evaluated like a fourth judge. With three
  judges and two labels there is always a majority; if a judge failed and the other two disagree,
  the jury has no verdict and it counts as wrong.

The bias analysis (self-preference, position and side bias) is described in
[bias_analysis.md](bias_analysis.md).
