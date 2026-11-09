# Multi-Agent Debate for Fact Verification

Project for the courses Intelligent Information Systems (IIS) and Natural Language Processing (NLP).

The idea: two LLMs debate whether a claim is true, based on evidence sentences from Wikipedia.
One argues that the claim is SUPPORTED and the other that it is REFUTED. Then three judge models
(from different model families) read the debate and decide. We compare this with simpler
baselines (one LLM alone, and a classic NLI model) and we check if the judges are biased,
for example if they prefer the debater from their own model family or the one who speaks first.

**Status:** Phase 1 (setup, data, API clients) - in progress

## Research questions

1. Does the debate verify claims better than a single LLM (with and without evidence) and a classic NLI model?
2. Do the judges prefer the debater from their own model family? Do they prefer the first speaker?
3. How much do the three judges agree, and is a majority vote of all three better than one judge?
4. (extension) What happens in the language of the debates (stance changes, hedging, faithfulness to the evidence)?

## Data

We use the FEVER v1.0 dev set (`shared_task_dev.jsonl`), only claims labeled SUPPORTS or REFUTES.
We took a balanced random sample of 200 claims (seed 42) and got the evidence sentences from the
FEVER Wikipedia dump. The first 10 claims are the pilot and the first 100 are the main run.
More details in [docs/data_preparation.md](docs/data_preparation.md).

## Models

All models are used with free tiers.

| Role | Model | Provider |
|---|---|---|
| Debater + judge (Google) | Gemini Flash-Lite | Google AI Studio |
| Debater + judge (OpenAI) | gpt-oss-120b | Groq |
| Judge (Meta, neutral) | llama-3.3-70b-versatile | Groq |
| NLI baseline | DeBERTa NLI model | Hugging Face (runs locally) |

The model ids, limits and parameters are in `config.yaml`.

## Setup

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add the API keys:
- Google AI Studio: https://aistudio.google.com/apikey
- Groq: https://console.groq.com/keys
- OpenRouter (optional, backup): https://openrouter.ai/keys

## Running

Run everything from the project folder:

```
python -m scripts.download_fever   # downloads FEVER into data/raw (the wikipedia dump is ~1.7 GB)
python -m scripts.prepare_data     # makes data/processed/fever_dev_sample.jsonl
python -m scripts.check_models     # checks that all models work
python -m pytest                   # tests
```

Because of the free tier limits, every API response is saved in `cache/llm_cache.jsonl`. If the same
request is sent again, the answer is taken from the cache, so we can stop a run and continue later.
The client also waits between requests so we stay under the per-minute limits, and retries when
the API returns a 429 error.

## Project structure

```
config.yaml        models, providers, limits, seed
data/processed/    our claim sample (data/raw is not in git)
src/data/          loading FEVER, getting evidence from the wikipedia dump, cleaning the text
src/llm/           API client, cache, rate limiter
src/agents/        debater and judge prompts (phase 2-3)
src/debate/        running the debates (phase 2-4)
src/baselines/     baselines B1, B2, B3 (phase 2)
src/evaluation/    metrics and bias tests (phase 3-4)
scripts/           scripts we run
tests/             tests
docs/              documentation
```

## Phases

1. Setup and pilot (10 claims)
2. Debate pipeline and baselines on 100 claims
3. Grading procedure for the judges
4. Judge bias experiment
5. Extensions (number of rounds, retrieval, linguistic analysis, demo)
6. Analysis and documentation
