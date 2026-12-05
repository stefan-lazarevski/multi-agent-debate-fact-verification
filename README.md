# Multi-Agent Debate for Fact Verification

A research implementation of automated fact verification with debating LLM agents.
Two language models argue about whether a claim is true, using evidence sentences from
Wikipedia, and three judge models from different model families decide the verdict.

The claims and evidence come from the [FEVER](https://fever.ai/dataset/fever.html) dataset.
All models are used through free API tiers.

---

## Goal

The project studies four questions:

1. Does a debate between two LLMs verify claims more accurately than a single LLM (with and
   without evidence) and a classic NLI model?
2. Are LLM judges biased toward the debater from their own model family, or toward the
   debater who speaks first?
3. How much do the three judges agree, and is a majority vote of all three better than any
   single judge?
4. How does the language of the debaters change during a debate (stance changes, hedging,
   faithfulness to the evidence)?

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
claim and argue from what they know. This is compared with the single models without evidence.

| Role | Model | Provider |
|---|---|---|
| Debater + judge (Google family) | `gemini-3.5-flash-lite` | Google AI Studio |
| Debater + judge (OpenAI family) | `openai/gpt-oss-120b` | Groq |
| Neutral judge (Alibaba family) | `qwen/qwen3.8-27b` | Groq |

The neutral judge was planned to be `llama-3.3-70b-versatile` (Meta), but Groq removed it and
no free Llama model was available, so we use Qwen instead.

All providers have an OpenAI compatible API, so one client is used for all of them. Every
request and response is saved in a cache file, so a run that stops (for example because of
the daily free limit) can be started again without repeating any request. The client also
waits between requests to stay under the per-minute limits and retries on `429` errors.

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

The processed claim sample is already in `data/processed/`. To build it again from the raw
FEVER files (the Wikipedia dump is about 1.7 GB):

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

The experiment without evidence uses the same scripts with `--no-evidence` (results in
`results/n100_no_evidence/`):

```bash
python -m scripts.run_debates --n 100 --no-evidence
python -m scripts.run_judges --n 100 --no-evidence
python -m scripts.evaluate_judges --n 100 --no-evidence
```

Further analyses of the finished run (no API calls; the transcript analysis runs two small
local models; all of them also take `--no-evidence`):

```bash
python -m scripts.analyze_errors --n 100
python -m scripts.analyze_cost --n 100
python -m scripts.analyze_transcripts --n 100
```

Run the tests:

```bash
python -m pytest
```

Models, limits, the sample size and the random seed are set in `config.yaml`. API keys come
from `.env`.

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
| `scripts/` | Runnable scripts (data, model check, debates, judges, baselines, evaluation). |
| `data/processed/` | The 200-claim sample with cleaned evidence and its statistics. |
| `results/` | Debates, judgments, baseline predictions and metrics, per sample size (`n10`, `n100`), and `n100_no_evidence` for the experiment without evidence. |
| `tests/` | Unit tests. |
| `docs/` | Documentation. |

---

## Documentation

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
