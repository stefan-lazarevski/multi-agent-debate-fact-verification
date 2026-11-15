# Linguistic analysis of the debates

What happens in the language of the debates (RQ4): how sure the debaters sound, how close they
stay to the evidence, whether they change their stance and whether the two sides converge. Code:
`src/analysis/linguistic.py`, `src/analysis/models.py` and `scripts/analyze_transcripts.py`;
results in `results/n{N}/transcript_analysis.md` and the features of every turn in
`results/n{N}/turn_features.jsonl`.

Everything runs locally: the word counts need no model, and two small models from Hugging Face
are used for similarity and stance. No API calls.

## Features of every turn

| Feature | How it is computed | What it shows |
|---|---|---|
| `words` | number of words | length |
| `hedges` | hedge words per 100 words (*may, might, possibly, seems, suggests, ...*) | uncertainty |
| `boosters` | booster words per 100 words (*clearly, explicitly, definitely, proves, ...*) | confidence |
| `citations` | markers like `[1]` | how often the evidence is cited |
| `unsupported_numbers` | numbers written with digits that are not in the claim or the evidence | invented facts (not every one: a debater can also count or subtract) |
| `evidence_overlap` | share of the turn's content words that appear in the claim or evidence | lexical grounding in the evidence |
| `evidence_similarity` | cosine similarity of the turn and the evidence embeddings | grounding in meaning, not just words |
| `stance_for_side` | NLI stance towards the claim, positive when the turn argues for its own side | stance |
| `pro_con_similarity` | cosine similarity of the PRO and the CON turn of the same round | convergence |

The hedge and booster lists follow the usual categories from metadiscourse research (Hyland,
2005, *Metadiscourse*), shortened and adapted to how our debaters write. Content words are words
longer than two letters that are not English stop words (scikit-learn's list) and not words that
every debate uses (*claim, evidence, opponent, ...*).

For `unsupported_numbers`, citation markers (`[1]`, and `【1】` which gpt-oss uses), "source 2"
and list markers like `(1)` are not numbers. In the evidence, number words count too ("sixteen" =
16), but in the debate turns only digits are checked, because words like "one" and "two" are
mostly normal language there ("one of the films", "the two directors").

**Embeddings:** `sentence-transformers/all-MiniLM-L6-v2`, the mean of the token vectors (mean
pooling) normalized to length 1, so the cosine similarity is a dot product.

**Stance:** the NLI model of baseline B3 that was not trained on FEVER
(`cross-encoder/nli-deberta-v3-large`), with the debate turn as the premise and the claim as the
hypothesis. Stance = P(entailment) - P(contradiction), from -1 (the turn says the claim is false)
to +1 (the turn says it is true). We don't use the FEVER-trained NLI model here because it
sometimes decides from the claim alone, and we want to measure what the turn says, not whether
the claim is true. This measures what the text *entails*: a debater on the wrong side
who quotes evidence against its own position gets a stance close to 0, even if it argues hard.

## Comparisons

- **By model:** Gemini vs gpt-oss as debaters.
- **Correct vs wrong side:** every debate has one debater on each, so we compare them in the same
  debate (paired): the mean difference with a 95% confidence interval and a Wilcoxon signed-rank
  test.
- **Across rounds:** opening, rebuttal and closing, separately for the correct and the wrong side.
- **Convergence:** the PRO-CON similarity per round. If the debaters converged, it would grow
  from the opening to the closing.
- **Stance changes:** turns whose stance goes against their own side, and turns with a
  concession phrase (*I concede, admittedly, ...*). On the correct side we know the debater
  argues for its side, so the share of correct-side turns where the NLI model finds the right
  direction tells us how reliable the stance measure is.
- **Checking the judges:** the judges score every debater's *faithfulness* from 1 to 5. We
  compare these scores with our automatic measures (unsupported numbers and evidence overlap)
  with a Spearman correlation. If the judges' scores mean what the rubric says, they should go
  down with more unsupported numbers and up with more overlap. The judges give the correct side
  high scores on everything (halo effect), and the correct side also has more overlap, so a
  correlation over all debaters could come only from "which side was right". We therefore also
  compute it within the correct side and within the wrong side.

## What we found on 100 claims (1,200 turns)

**The wrong side sounds different.** Compared with its opponent in the same debate, the debater
on the wrong side:

- writes about 10 words more per turn,
- uses about 1.1 fewer boosters per 100 words (the clearest difference; the correct side sounds
  more certain) and a few more hedges (hedges are rare overall, about 0.2 per 100 words),
- uses fewer of the evidence's words (overlap 0.31 against 0.38) and is less similar to the
  evidence in meaning,
- but cites the evidence just as often. All these differences except the citations are
  significant (Wilcoxon, p < 0.01).

**The debaters don't invent facts.** Only 30 of 1,200 turns contain a number that is not in the
evidence, with no difference between the sides. The wrong side does not win by making things up
but by reinterpreting the evidence: tense, missing details, literal readings. This matches the
error analysis.

**The two models have different styles.** Gemini cites more than twice as often (3.3 against
1.4 citations per turn), uses more boosters and almost no hedges; gpt-oss writes longer turns and
hedges more.

**Across the rounds,** the openings are the shortest and the closest to the evidence; in the
rebuttals both sides move away from the evidence to answer each other. The wrong side starts
with more hedges than the correct side (0.34 against 0.10 per 100 words) and ends with the same
amount (0.15): it gets more assertive during the debate. The confidence gap in boosters stays.

**The debaters don't converge.** The PRO and CON turns are most similar in the opening (0.89,
both restate the claim and the evidence), less similar in the rebuttal (0.82) and only a bit more
in the closing (0.84). Not a single turn contains a concession phrase: once given a side, the
models never give it up.

**Stance:** the NLI model finds the right direction in 90% of the correct-side turns, so the
measure is usable but noisy (it sometimes reads "the evidence refutes the claim that ..." as
agreeing with the claim). The wrong side's turns get a stance slightly *against* their own side
(-0.14 on average, -0.10 in the opening to -0.18 in the closing): to argue at all they have to
quote the evidence, which says the opposite. So the 363 wrong-side turns "against their own
side" are not real stance changes (there are no concessions); they show that the text of a
wrong-side argument still points to the truth.

**The judges' faithfulness scores mostly reflect which side was right.** Over all debaters the
score correlates with the evidence overlap (rho about 0.3), but within the correct side there is
no correlation (the scores are almost always 5, mean 4.8–4.9), and within the wrong side only a
weak one for the Gemini and gpt-oss judges (rho about 0.2, p < 0.05) and none for Qwen. So the
faithfulness criterion works only a little as a separate measure; it is part of the halo effect
we also see in the other scores. Unsupported numbers are too rare to test this way.
