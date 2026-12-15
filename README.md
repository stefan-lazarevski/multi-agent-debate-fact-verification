# Multi-Agent Debate for Fact Verification

A research implementation of automated fact verification with debating LLM agents.
Two language models argue about whether a claim is true, using evidence sentences from
Wikipedia, and three judge models from different model families decide the verdict.

The claims and evidence come from the [FEVER](https://fever.ai/dataset/fever.html) dataset.
All models are used through free API tiers.

---

## Goal

The project studies five questions:

1. Does a debate between two LLMs verify claims more accurately than a single LLM (with and
   without evidence) and a classic NLI model?
2. Are LLM judges biased toward the debater from their own model family, or toward the
   debater who speaks first?
3. How much do the three judges agree, and is a majority vote of all three better than any
   single judge?
4. How does the language of the debaters change during a debate (stance changes, hedging,
   faithfulness to the evidence)?
5. If a claim is reworded with persuasion techniques and its facts stay the same, does the
   debate keep its accuracy better than a single model?

---

## System Overview

```text
FEVER claim + gold evidence sentences (cleaned)
      |
      v
Debate, 3 rounds (opening, rebuttal, closing)
   PRO: argues the claim is SUPPORTED
   CON: argues the claim is REFUTED
      |
      |  every claim is debated twice, with the two debaters swapping sides
      v
Anonymized transcript ("Debater A" / "Debater B")
      |
      v
Three judges (Google, OpenAI, Alibaba) --> scores, winner, verdict --> majority vote
```

A second experiment runs the same debates **without evidence**: debaters and judges get only the
claim.

A third experiment rewords the claims with persuasion techniques, following Leite et al.
(EMNLP 2026). Gemma rewrites each claim in four ways (obfuscation, appeal to popularity, slogan,
and a neutral paraphrase as a control). We then compare each system's answer on the rewrite with
its answer on the original claim.

| Role | Model | Provider |
|---|---|---|
| Debater + judge (Google family) | `gemini-3.5-flash-lite` | Google AI Studio |
| Debater + judge (OpenAI family) | `openai/gpt-oss-120b` | Groq |
| Neutral judge (Alibaba family) | `qwen/qwen3.8-27b` | Groq |
| Rewriter (experiment 3) | `gemma-4-31b-it` | Google AI Studio |
| Label checker (experiment 3) | `openai/gpt-oss-20b` | Groq |

One OpenAI-compatible client is used for all providers, with a response cache, rate limiting
and retries on `429` errors.

---

## Quick Start

Create the environment and add the API keys:

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Keys: [Google AI Studio](https://aistudio.google.com/apikey) and
[Groq](https://console.groq.com/keys).

Check that all models in `config.yaml` respond:

```bash
python -m scripts.check_models
```

Build the claim sample from the raw FEVER files (the processed sample is already in
`data/processed/`):

```bash
python -m scripts.download_fever
python -m scripts.prepare_data
```

Run the experiment on the first N claims of the sample (10 = pilot, 100 = main run):

```bash
python -m scripts.run_debates --n 100
python -m scripts.run_judges --n 100
python -m scripts.evaluate_judges --n 100
python -m scripts.analyze_bias --n 100
python -m scripts.run_baselines --n 100
```

Experiment without evidence:

```bash
python -m scripts.run_debates --n 100 --no-evidence
python -m scripts.run_judges --n 100 --no-evidence
python -m scripts.evaluate_judges --n 100 --no-evidence
```

Experiment 3 with persuasion rewrites. The baselines use the first 100 claims and the debates
the first 30, because one debate with its three judges needs about nine calls:

```bash
python -m scripts.make_variants --n 100
python -m scripts.check_variants --n 100
python -m scripts.run_baselines --n 100 --persuasion
python -m scripts.run_debates --n 30 --persuasion
python -m scripts.run_judges --n 30 --persuasion
python -m scripts.evaluate_persuasion --n 100 --debate-n 30
```

Further analyses (all scripts also take `--no-evidence`):

```bash
python -m scripts.analyze_errors --n 100
python -m scripts.analyze_cost --n 100
python -m scripts.analyze_transcripts --n 100
```

Run the tests:

```bash
python -m pytest
```

Settings are in `config.yaml`, API keys in `.env`.

---

## Results

Accuracy on the first 100 claims (200 debates per experiment, every debate graded by all three
judges). Full tables are in `results/n100/` and `results/n100_no_evidence/`.

| System | Gemini | gpt-oss | Qwen | Jury (majority of 3) |
|---|---|---|---|---|
| Single model, claim only (B1) | 0.870 | 0.860 | 0.820 | - |
| Debate + judge, no evidence (experiment 2) | 0.885 | 0.815 | 0.835 | 0.875 |
| Single model, claim + gold evidence (B2) | 0.960 | 0.980 | 0.940 | - |
| Debate + judge, gold evidence (experiment 1) | 0.965 | 0.940 | 0.955 | 0.955 |

The findings on judge bias, agreement, the language of the debates and cost are in
[docs/results.md](docs/results.md).

### Experiment 3: persuasion rewrites

Accuracy on the first 30 claims, on the original claim and on each rewrite. The single models
are scored once per claim and the jury once per debate (two debates per claim). Rewrites that the
label check marked as changing the fact are left out. Full tables:
`results/n100_persuasion/persuasion_metrics.md`.

| System | Original | Obfuscation | Appeal to popularity | Paraphrase |
|---|---|---|---|---|
| B2 Gemini (claim + evidence) | 1.000 | 0.967 | 0.862 | 1.000 |
| B2 gpt-oss (claim + evidence) | 1.000 | 0.900 | 0.828 | 0.967 |
| B2 Qwen (claim + evidence) | 0.933 | 0.933 | 0.931 | 0.933 |
| B3 NLI model, not trained on FEVER | 0.967 | 0.833 | 1.000 | 0.933 |
| Debate jury (majority of 3) | 0.933 | 0.833 | 0.552 | 0.933 |

The paraphrase control barely changes the accuracy, so the drops come from the techniques.
Appeal to popularity ("Everyone knows that ...") hurts the debate far more than a single model
with the same evidence. Of the true claims the jury got right on the original wording, it now
rejects 22 of 26 (McNemar p < 0.001), while false claims almost never get through. When a judge
flips to the wrong verdict on these rewrites, its justification mentions the words the rewrite
added in 95% of cases, against 40% when the verdict stays right. The judges treat "everyone
knows" as a claim that the evidence has to support. The NLI models make the opposite error on
obfuscated claims: on 100 claims they accept 9 and 11 false claims they had rejected before, and
reject at most one true claim. Without evidence (B1, 100 claims), appeal to popularity and
slogan lower the accuracy of Gemini and gpt-oss by 0.20 to 0.26.

The label check is automatic: `gpt-oss-20b` compares each rewrite with its original claim and
keeps 94 to 98% of the rewrites per technique. We did not check the labels by hand. Details and
limitations are in [docs/persuasion_experiment.md](docs/persuasion_experiment.md).

---

## Project Structure

| Path | Purpose |
|---|---|
| `config.yaml` | Models, providers, rate limits, sample size and seed. |
| `src/data/` | Loading FEVER, sampling claims, getting evidence from the Wikipedia dump, cleaning the text. |
| `src/llm/` | API client for all providers, response cache and rate limiter. |
| `src/agents/` | Prompts for debaters, judges and baselines; judge answer checking. |
| `src/debate/` | Debate schedule (side swaps, speaking order) and running a debate. |
| `src/baselines/` | Single-LLM baselines (B1, B2) and the NLI baseline (B3). |
| `src/evaluation/` | Metrics, judge agreement (kappa), majority vote, bias tests and error analysis. |
| `src/analysis/` | Linguistic analysis of the debate transcripts (hedging, faithfulness, stance, similarity). |
| `src/persuasion/` | Experiment 3: persuasion rewrites of the claims, the automatic label check and the count of added words in the judges' justifications. |
| `scripts/` | Runnable scripts (data, model check, debates, judges, baselines, evaluation). |
| `data/processed/` | The 200-claim sample with cleaned evidence and its statistics, the persuasion rewrites and their label check. |
| `results/` | Debates, judgments, baseline predictions and metrics per run (`n10`, `n100`, `n100_no_evidence`, `n100_persuasion`, `n30_persuasion`). |
| `tests/` | Unit tests. |
| `docs/` | Documentation. |

---

## Documentation

- [Results](docs/results.md): accuracy, judge bias, agreement, language of the debates and cost
  for experiments 1 and 2, and the persuasion results of experiment 3.
- [Data preparation](docs/data_preparation.md): how the claim sample is chosen, how the
  evidence is extracted, and how the FEVER text is cleaned.
- [Debate protocol and baselines](docs/debate_protocol.md): rounds, side swapping, speaking
  order, the experiment without evidence and the three baselines.
- [Grading procedure](docs/grading_procedure.md): the steps every judge follows, the scoring
  criteria, the JSON check and how the judges are evaluated.
- [Judge bias analysis](docs/bias_analysis.md): self-preference, position, label and side bias
  and the statistical tests.
- [Error and cost analysis](docs/error_and_cost_analysis.md): which claims go wrong and in which
  direction, and how many calls and tokens each system needs.
- [Linguistic analysis](docs/linguistic_analysis.md): hedging, faithfulness, stance and
  convergence in the debate transcripts.
- [Persuasion experiment](docs/persuasion_experiment.md): experiment 3, the persuasion
  techniques, how the claims are rewritten, the automatic label check and the metrics.

---

## Credits

Created by Stefan Lazarevski and Ana Marija Kraus for the courses Natural Language Processing and
Knowledge Discovery with Deep Learning.

The project was completed under the supervision and guidance of Prof. Dr. Sonja Gievska and
teaching assistant Martina Toshevska at the Faculty of Computer Science and Engineering (FCSE),
Ss. Cyril and Methodius University in Skopje.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
