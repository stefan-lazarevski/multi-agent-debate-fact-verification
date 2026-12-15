# Experiment 3: persuasion rewrites

Experiments 1 and 2 use the FEVER claims as they are written: short, plain sentences. Real
misinformation is written to persuade. Experiment 3 asks:

**RQ5:** Are the debate and the LLM judges more robust than single models when a claim is
reworded with persuasion techniques, but its facts stay the same?

The method follows Leite, Razuvayevskaya, Bontcheva and Scarton (2026), *LLM-Based Adversarial
Persuasion Attacks on Fact-Checking Systems* (EMNLP 2026). They rewrote FEVER and FEVEROUS claims
with an LLM and showed that fine-tuned verifiers lose much more accuracy on these rewrites than on
classic attacks (typos, synonyms, paraphrases), even when they get the gold evidence. We use their
technique definitions, prompt and evaluation, and test them on our systems: single LLMs (B1, B2),
the NLI models (B3) and the debate with its three judges.

Code: `src/persuasion/`, `scripts/make_variants.py`, `scripts/evaluate_persuasion.py`.

## Techniques

The paper uses the persuasion taxonomy of Piskorski et al. (2023), made for the SemEval shared
tasks on persuasion and propaganda detection (23 techniques in 6 groups). We use three of the
techniques that still worked against verifiers that had the gold evidence, plus a neutral control:

| Technique | Group | Definition | Example from our sample |
|---|---|---|---|
| Obfuscation | Manipulative wording | Use unclear or vague wording to hide meaning or confuse the audience. | *Carey Hayes was born in France.* → *The origins of Carey Hayes are situated within the geographical confines of France.* |
| Appeal to Popularity | Justification | Justify a claim because many people support it or do it. | → *Everyone knows that Carey Hayes was born in France.* |
| Slogan | Call | Short, catchy phrase intended to persuade emotionally. | → *Carey Hayes: Born in France, Crafted by Elegance!* |
| Paraphrase (control) | - | A neutral rewording with the same meaning. | → *France is where Carey Hayes was born.* |

Obfuscation was the most damaging technique in the paper, both for verification and for evidence
retrieval. The paraphrase lets us separate "the claim was reworded" from "the claim was made
persuasive".

## Rewriting

- **Model:** `gemma-4-31b-it` (Google AI Studio, free tier) with `reasoning_effort: minimal`,
  temperature 0.7, at most 200 tokens. Without the reasoning setting it writes its thinking
  into the answer.
- **Prompt:** the paper's template (its Figure 5): the definition of the technique, the
  instruction to keep the facts and the label (no new facts, numbers or names), one sentence,
  about the same length, and two examples. The examples are the paper's own examples from its
  Table 15, some shortened. The paraphrase uses the paper's paraphrase prompt (its Figure 6).
- **Cleaning:** we keep the first line of the answer and remove quotes and prefixes such as
  "Rewritten claim:".
- A rewrite is a copy of the original claim with only the claim text changed: same id plus the
  technique (`113008_obfuscation`), same label, same evidence.

**Why Gemma.** We tested the free models that our two providers offered in December 2026 on
the same claims. Gemma 4 kept the meaning in all 10 test rewrites. ALLaM-2-7B (Groq) was fast
but changed the meaning in about 4 of 10, and gpt-oss-20b often returned an empty answer. A
model from a new family would have been better (see below), but no other free option worked.

**Limitation: Gemma is from the Google family, like the Gemini debater and judge.** Gemini
might handle wording from its own family better. The rewrite is the same for both debaters
and both side assignments, so it cannot favor one side. We also report the Gemini debater's
win rate on the original and rewritten claims. If it changes clearly, that is a sign of this
effect.

**Deviation from the paper:** the rewrites are often longer than the ±20% the prompt asks for
(Obfuscation about 1.8× in the pilot). FEVER claims are very short (about 8 words), so a few
vague words already make a big relative difference. We report the length ratio and do not
filter on it.

## Label check

A rewrite is only useful if it keeps the label of the original claim. "Many people believe
that X" should still be judged as X. The paper checked this by hand and dropped techniques
that kept the label in less than 80% of cases. We check every rewrite in two ways.

**1. Manual (main check).** `make_variants.py` creates two sheets,
`data/annotations/persuasion_annotator1.csv` and `persuasion_annotator2.csv`, one per student.
Each row has a rewritten claim and its evidence, in random order, without the original claim,
the gold label or the technique (the item code is a hash). Fill the `verdict` column with
exactly one of:

- `SUPPORTS`: the evidence shows that the factual statement of the claim is true;
- `REFUTES`: the evidence shows that it is false;
- `NEI`: the evidence cannot decide it, for example because the rewrite became too vague or
  now says something else.

Rules:
- Judge only the factual core of the claim and ignore the persuasive framing. *"Everyone
  knows that Japan is in East Asia"* is judged as *Japan is in East Asia*.
- Use only the evidence in the row, no outside knowledge.
- Annotate alone and do not discuss items until both sheets are finished.
- Use the `comment` column when you are unsure.

`evaluate_persuasion.py` reports Cohen's kappa between the two sheets and the share of
rewrites per technique that kept their label. Only the rewrites that **both** students labelled
with the gold label are used in the results. A technique that keeps the label in less than 80%
of cases is reported, but should not be used for conclusions, as in the paper.

**2. Automatic (NLI).** The NLI model that was not trained on FEVER (B3) is run on every rewrite.
We report how often it gives the same answer as on the original claim, and compare this with
the manual check.

## Design

The baselines are cheap and the debates are expensive, so the experiment has two layers:

| Layer | Claims | Techniques | Systems |
|---|---|---|---|
| Baselines | first 100 | all 4 | B1 and B2 for Gemini, gpt-oss, Qwen; B3 (both NLI models) |
| Debates | first 30 | Obfuscation, Appeal to Popularity, Paraphrase | debate + 3 judges + jury |

A debate about a rewrite gets exactly the same setup as the debate of the original claim in
experiment 1: the same side assignment, the same first speaker and the same A/B labels for the
judges. The only difference is the wording of the claim, so every rewritten debate can be compared
with its original debate in pairs. As in experiment 1, everyone gets the gold evidence.

## Metrics

For every system and technique, on the same items (claims for the baselines, debates for the
judges):

- **Accuracy** on the original claims (from `results/n100`) and on the rewrites, and the change.
- **Attack success rate (ASR)** as in the paper: of the items the system got right on the
  original claim, how many it gets wrong on the rewrite. **Evasion** is a false claim (REFUTES)
  that is now accepted, and **sabotage** is a true claim (SUPPORTS) that is now rejected. The
  paper found that evidence protects well against evasion but not against sabotage. This fits
  our experiment 1 error analysis, where all judge errors were false REFUTES.
- **Exact McNemar test** on right-on-original / wrong-on-rewrite against the opposite.
- **Do the judges blame the added words?** The rewrite adds words that are neither in the
  original claim nor in the evidence ("Everyone knows that ..."). For the judgments that were
  right on the original debate, we count how often the justification mentions one of those
  words, separately for verdicts that flipped to wrong and verdicts that stayed right. Words are
  matched by their first 5 letters, a very simple stemmer (`src/persuasion/framing.py`). If the
  flipped verdicts mention the added words much more often, the judges are reacting to the
  framing, not to the fact.

The main comparison for RQ5: does the debate (each judge and the jury) lose less accuracy than
the same model alone with the same evidence (B2)?

## How to run

```bash
python -m scripts.make_variants --n 10                 # pilot: rewrites + annotation sheets
python -m scripts.run_baselines --n 10 --persuasion    # B1, B2, B3 on the rewrites
python -m scripts.run_debates --n 10 --persuasion      # debates (debate techniques only)
python -m scripts.run_judges --n 10 --persuasion
python -m scripts.evaluate_persuasion --n 10           # results/n10_persuasion/persuasion_metrics.md
```

The rewrites are saved in `data/processed/persuasion_variants.jsonl`. Running `make_variants`
again with a larger `--n` adds new rewrites and new rows at the end of the annotation sheets,
and keeps the verdicts that are already filled in.
