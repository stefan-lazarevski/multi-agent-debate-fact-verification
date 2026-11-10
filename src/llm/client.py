import logging
import os
import random
import time
from datetime import datetime

import openai

from src.config import project_path
from src.llm.cache import Cache, make_key
from src.llm.rate_limiter import RateLimiter

log = logging.getLogger(__name__)


class QuotaExhausted(Exception):
    """The provider wants us to wait too long, usually because the daily limit is used up."""


class LLMClient:
    """One client for all models.

    Google AI Studio, Groq and OpenRouter all have an OpenAI compatible API, so we
    use the openai package for all of them and only change base_url and the key.
    Models are called by their name in config.yaml (gemini, gpt_oss, llama).
    """

    def __init__(self, config):
        self.config = config
        self.settings = config["llm"]
        self.cache = Cache(project_path(self.settings["cache_path"]))
        self.clients = {}
        self.limiters = {}

    def get_client(self, provider):
        if provider not in self.clients:
            p = self.config["providers"][provider]
            api_key = os.getenv(p["api_key_env"])
            if not api_key:
                raise RuntimeError(f"{p['api_key_env']} is missing, add it to the .env file")
            self.clients[provider] = openai.OpenAI(
                base_url=p["base_url"],
                api_key=api_key,
                timeout=self.settings["timeout_seconds"],
                max_retries=0,  # we do the retries ourselves below
            )
        return self.clients[provider]

    def get_limiter(self, model_name):
        if model_name not in self.limiters:
            limits = self.config["models"][model_name].get("limits", {})
            self.limiters[model_name] = RateLimiter(
                limits.get("requests_per_minute"), limits.get("tokens_per_minute")
            )
        return self.limiters[model_name]

    def list_models(self, provider):
        return sorted(m.id for m in self.get_client(provider).models.list())

    def chat(self, model_name, messages, temperature=None, max_tokens=None, tag=None, use_cache=True):
        """Send messages to a model and return a dict with the answer ("text") and some info.

        tag is only saved for us to know where the call came from, e.g. "pilot/claim_5".
        use_cache=False is only for check_models.py where we want a real request.
        """
        model = self.config["models"][model_name]
        params = dict(model.get("params") or {})
        if temperature is not None:
            params["temperature"] = temperature
        if max_tokens is not None:
            params["max_tokens"] = max_tokens

        key = make_key(model["provider"], model["model_id"], messages, params)
        if use_cache and self.cache.get(key):
            return {**self.cache.get(key), "cached": True}

        record = self.call_api(model_name, model, messages, params)
        record["key"] = key
        record["tag"] = tag
        self.cache.add(record)
        return {**record, "cached": False}

    def call_api(self, model_name, model, messages, params):
        client = self.get_client(model["provider"])
        limiter = self.get_limiter(model_name)
        # rough estimate, around 4 characters per token
        estimate = sum(len(m["content"]) for m in messages) // 4 + params.get("max_tokens", 500)
        retries = self.settings["max_retries"]

        for attempt in range(retries + 1):
            waited = limiter.wait(estimate)
            if waited:
                log.info("%s: waited %ds because of rate limits", model_name, waited)

            start = time.time()
            try:
                response = client.chat.completions.create(
                    model=model["model_id"], messages=messages, **params
                )
            except openai.RateLimitError as e:
                # the message says which limit we hit (per minute, per day, tokens or requests)
                log.warning("%s: 429 too many requests: %s", model_name, str(e)[:300])
                wait = self.wait_time_429(e, attempt)
                log.warning("%s: waiting %.0fs", model_name, wait)
            except (openai.APIConnectionError, openai.APITimeoutError, openai.InternalServerError) as e:
                wait = self.backoff(attempt)
                log.warning("%s: %s, waiting %.0fs", model_name, type(e).__name__, wait)
            else:
                record = self.make_record(model_name, model, messages, params, response, time.time() - start)
                limiter.set_last_tokens(record["usage"].get("total_tokens", estimate))
                return record

            if attempt < retries:
                time.sleep(wait)

        raise RuntimeError(f"{model_name}: request failed {retries + 1} times")

    def backoff(self, attempt):
        # exponential backoff: 2, 4, 8, 16... seconds (+ a bit of random so requests don't line up)
        wait = min(self.settings["backoff_max_seconds"], self.settings["backoff_base_seconds"] * 2 ** attempt)
        return wait + random.random()

    def wait_time_429(self, error, attempt):
        # Groq sends a retry-after header that tells us how long to wait
        retry_after = error.response.headers.get("retry-after")
        if retry_after is None:
            return self.backoff(attempt)
        retry_after = float(retry_after)
        if retry_after > self.settings["max_retry_after_seconds"]:
            raise QuotaExhausted(
                f"provider says wait {retry_after:.0f}s, probably the daily limit. "
                "Run again later, finished calls are in the cache."
            )
        return retry_after + random.random()

    def make_record(self, model_name, model, messages, params, response, latency):
        choice = response.choices[0]
        # gpt-oss also returns its reasoning in an extra field (not in the normal openai format)
        extra = choice.message.model_extra or {}
        usage = response.usage.model_dump() if response.usage else {}
        return {
            "model_name": model_name,
            "provider": model["provider"],
            "model_id": model["model_id"],
            "messages": messages,
            "params": params,
            "text": choice.message.content or "",
            "reasoning": extra.get("reasoning"),
            "finish_reason": choice.finish_reason,
            "usage": {k: v for k, v in usage.items() if isinstance(v, int)},
            "latency": round(latency, 2),
            "time": datetime.now().isoformat(timespec="seconds"),
        }
