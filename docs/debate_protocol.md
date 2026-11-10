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
