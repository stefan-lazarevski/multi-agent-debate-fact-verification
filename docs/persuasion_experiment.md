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

Code: `src/persuasion/`, `scripts/make_variants.py`, `scripts/check_variants.py`,
`scripts/evaluate_persuasion.py`.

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
that kept the label in less than 80% of cases. We had no time for a manual check, so we check
every rewrite automatically, in two independent ways. A manual check is left as future work.

**1. Checker LLM (used to filter).** `check_variants.py` gives `gpt-oss-20b` (Groq) pairs of an
original claim and its rewrite and asks if the rewrite still states the same core fact (SAME)
or adds, removes or changes a fact (CHANGED). It is told to ignore the persuasive framing and the
style. The checker sees neither the evidence nor the label, so it cannot decide the claim
itself; it only compares the two sentences. It is from a different family than the rewriter
(Gemma, Google), so it has no reason to be lenient with the rewrites. It is from the same family
as one debater and judge (gpt-oss-120b), but it does a different task (comparing two
sentences, not verifying a claim). Ten pairs go in one request because Groq's free tier allows
only 100 requests per model per day. Prompt: `src/persuasion/label_check.py`, results:
`data/processed/persuasion_label_check.jsonl`. **Only rewrites marked SAME are used in the
results.**

**2. NLI model (reported only).** The NLI model that was not trained on FEVER (B3) is run on
every rewrite. We report how often it gives the same answer as on the original claim, and how
often the two checks agree. We do not filter on it, because a different NLI answer can also be
a successful attack, which is exactly what we want to measure.

A technique where many rewrites are marked CHANGED is reported, but conclusions about it are
weaker, as in the paper (80% rule).

**Limitation:** both checks are automatic. A checker LLM can miss subtle changes of meaning, and
"Everyone knows that X" is SAME only under our definition (the factual core counts, not the
framing).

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
python -m scripts.make_variants --n 10                 # pilot: rewrites
python -m scripts.check_variants --n 10                # automatic label check
python -m scripts.run_baselines --n 10 --persuasion    # B1, B2, B3 on the rewrites
python -m scripts.run_debates --n 10 --persuasion      # debates (debate techniques only)
python -m scripts.run_judges --n 10 --persuasion
python -m scripts.evaluate_persuasion --n 10           # results/n10_persuasion/persuasion_metrics.md
```

The rewrites are saved in `data/processed/persuasion_variants.jsonl`. Running `make_variants`
again with a larger `--n` adds new rewrites and keeps the existing ones. The full run used
`--n 100` for the rewrites, the label check and the baselines, and `--n 30` for the debates
and judges, then `python -m scripts.evaluate_persuasion --n 100 --debate-n 30`.
