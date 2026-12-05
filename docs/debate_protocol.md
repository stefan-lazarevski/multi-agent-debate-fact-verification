# Debate protocol and baselines

How the debates are run (`src/debate/`, `src/agents/prompts.py`) and how the baselines work
(`src/baselines/`). All settings are in the `debate`, `baselines` and `nli` parts of `config.yaml`.

## Debaters

| Debater | Model | Provider |
|---|---|---|
| Google family | `gemini-3.5-flash-lite` | Google AI Studio |
| OpenAI family | `openai/gpt-oss-120b` (reasoning effort `low`) | Groq |

- **PRO** argues that the claim is SUPPORTED by the evidence, **CON** that it is REFUTED. The
  sides are given regardless of the true label, so in every debate one debater defends the
  wrong answer.
- Both debaters get the claim and the cleaned gold evidence sentences (numbered, with the page
  title in front). They are told to use only this evidence and not to make up facts.
- Temperature 0.7 for the debaters. Every response is cached, so a debate is exactly the same
  when the scripts are run again.

## Rounds

Three rounds: **opening**, **rebuttal** and **closing**. In every round both debaters speak once,
so a debate has 6 turns. Each debater sees everything that was said before its turn. Every turn
should be under 150 words (this is in the prompt; `max_tokens` is 1024 because gpt-oss also
counts its hidden reasoning in it).

If a turn is longer than 200 words (`max_words`), the debater gets it back once with the message
that it is too long and must be rewritten in under 150 words. The opponent and the judges see
only the rewritten turn; the long version is kept in the debate file (`original`), and its tokens
count in the cost analysis. If the rewritten turn is still too long it is used anyway. In
experiment 1 no turn was over 200 words (the longest had 188), so this never happened there.
Without evidence gpt-oss wrote much longer turns (in the pilot 17 of its 60 turns were over 200
words, up to 389), mostly with invented details, so the retry was added to keep turn lengths
comparable between the debaters and between the two experiments.

The debaters see the sides as "PRO" and "CON" only. Model names are never in any prompt.

## Side swapping

Every claim is debated twice:

1. Gemini = PRO, gpt-oss = CON
2. gpt-oss = PRO, Gemini = CON

If a judge always picks the same model, no matter which side it argues, that is a preference for
the model. If it picks the same side no matter which model argues it, that is a preference for
the side.

## Speaking order

Who speaks first is random but balanced (`src/debate/schedule.py`). The claims of each label are
taken in pairs, and for each of the two side assignments one claim of the pair gets PRO first and
the other CON first. Because of this, in the first 10, 100 or 200 claims PRO and CON speak first
equally often, for both side assignments and both labels. This lets us measure position bias.

Each pair has its own random generator seeded with the global seed and the claim id, so the
pilot debates are exactly the same debates as the first 10 claims of the main run.

## Experiment 2: debates without evidence

With the gold evidence the task is easy: the single models with evidence (B2) already reach
94-98%, so a debate has almost nothing to fix. In the second experiment nobody gets the
evidence, and the models have to argue from what they know. The single model without evidence
(B1, 82-87%) is the fair comparison here. Together the two experiments form a 2x2 design:

| | No evidence | Gold evidence |
|---|---|---|
| Single model | B1 | B2 |
| Debate + judges | experiment 2 | experiment 1 |

Everything else is the same as in experiment 1: the same 100 claims, the same debaters, side
swaps, speaking order (the schedule does not depend on the evidence), rounds, word limit and
temperature. Only the prompts change:

- The debaters get only the claim. They are told that they have no evidence, should argue from
  what they know, use concrete facts that can be checked (names, dates, places, numbers) and not
  make up facts. In the opening instruction "based on the evidence" becomes "based on facts you
  know".
- The judges get no evidence either (see the [grading procedure](grading_procedure.md)).
  Otherwise a judge could simply check the claim against the evidence, which is B2 with extra
  steps.

The prompts of experiment 1 were not changed, so its cached answers are still used.
Run it with `--no-evidence`; the results are saved in `results/n100_no_evidence/`. The baselines
are the same for both experiments and stay in `results/n100/`.

## Baselines

| | Input | Models |
|---|---|---|
| **B1** | claim only (the model must use its own knowledge) | Gemini, gpt-oss, Qwen |
| **B2** | claim + the same gold evidence as the debaters | Gemini, gpt-oss, Qwen |
| **B3** | evidence as premise, claim as hypothesis | two DeBERTa NLI models, run locally |

**B1 and B2** use temperature 0 and ask for one word, SUPPORTS or REFUTES. The answer is parsed
by looking for these words (also SUPPORTED / REFUTED). Gemini sometimes explains first and gives
the answer on the last line, and the explanation can repeat "supports or refutes", so we look at
the last line first and only then at the whole answer. If we still find neither or both, the
prediction is invalid and counts as wrong.

**B3** uses two NLI models:

| Name | Model | Trained on |
|---|---|---|
| `no_fever` | `cross-encoder/nli-deberta-v3-large` | MNLI, SNLI |
| `with_fever` | `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli` | MNLI, FEVER-NLI, ANLI, LingNLI, WANLI |

The second model was trained on data made from FEVER, so it has seen claims and evidence very
similar to ours and its score is inflated. `no_fever` is the fair B3 baseline, and `with_fever`
shows how big the effect of training on FEVER is.

NLI models predict three classes (entailment, neutral, contradiction) but our task has only two.
We compare only the entailment and contradiction probabilities: if entailment is higher the
prediction is SUPPORTS, otherwise REFUTES. The neutral probability is saved too. The premise is
all evidence sentences joined together, each with its page title. If the input is longer than
512 tokens the evidence is cut, never the claim.

### Sanity check of the NLI models

On the pilot both NLI models were very confident (usually above 0.99). To check that this is not
a bug, we gave each of the 10 pilot claims the evidence of a different, unrelated claim. A
model that really compares claim and evidence should then answer "neutral". What we saw:

- `no_fever` answered **contradiction** (0.996-1.000) for 8 of the 10 unrelated pairs. This is
  a known property of models trained on SNLI: in SNLI, two sentences that describe different
  situations were labeled as contradiction, so the model learned "unrelated = contradiction".
  With our two-class mapping this means `no_fever` predicts REFUTES whenever the evidence does
  not clearly entail the claim. With gold evidence this is rarely a problem, but it matters if
  the evidence is retrieved automatically.
- `with_fever` answered **neutral** for 8 of the 10 pairs, as it should. But for "A monk
  practices asceticism." it answered entailment (0.95) with evidence about a screenwriter. This
  suggests the model sometimes judges from the claim alone, a known artifact of models trained on
  FEVER (Schuster et al., 2019, "Towards Debiasing Fact Verification Models").

So the high confidence is normal for these models and is not a bug: the gold evidence usually
says almost the same thing as the claim, or the opposite. But the numbers are not calibrated
probabilities, and we should not read 0.99 as "99% sure".

## Metrics

For every system: accuracy, precision, recall and F1 per class, macro F1 and the confusion matrix
(`src/evaluation/metrics.py`, using scikit-learn).
