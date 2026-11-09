from types import SimpleNamespace

import openai
import pytest

from src.llm import client as client_module
from src.llm.cache import Cache, make_key
from src.llm.client import LLMClient, QuotaExhausted

MESSAGES = [{"role": "user", "content": "hi"}]


def test_cache_key():
    a = make_key("groq", "m", MESSAGES, {"temperature": 0, "max_tokens": 10})
    b = make_key("groq", "m", MESSAGES, {"max_tokens": 10, "temperature": 0})
    c = make_key("groq", "m", MESSAGES, {"temperature": 0.5, "max_tokens": 10})
    assert a == b
    assert a != c


def test_cache_survives_broken_line(tmp_path):
    path = str(tmp_path / "cache.jsonl")
    Cache(path).add({"key": "abc", "text": "x"})
    with open(path, "a") as f:
        f.write('{"key": "half')  # like when the script is killed while writing
    assert Cache(path).get("abc")["text"] == "x"


# --- client tests with a fake API (no real requests) ---

def fake_response(text):
    message = SimpleNamespace(content=text, model_extra={"reasoning": "thinking..."})
    usage = SimpleNamespace(model_dump=lambda: {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5})
    return SimpleNamespace(choices=[SimpleNamespace(message=message, finish_reason="stop")], usage=usage)


def error_429(retry_after):
    response = SimpleNamespace(status_code=429, headers={"retry-after": str(retry_after)}, request=None)
    return openai.RateLimitError("rate limited", response=response, body=None)


class FakeAPI:
    def __init__(self, answers):
        self.answers = answers
        self.requests = []

    def create(self, **kwargs):
        self.requests.append(kwargs)
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer


def make_client(tmp_path, monkeypatch, answers):
    monkeypatch.setattr(client_module.time, "sleep", lambda s: None)
    config = {
        "providers": {"fake": {"base_url": "http://localhost", "api_key_env": "FAKE_KEY"}},
        "models": {"m": {"provider": "fake", "model_id": "fake-model", "params": {"reasoning_effort": "low"}}},
        "llm": {"cache_path": str(tmp_path / "cache.jsonl"), "timeout_seconds": 5, "max_retries": 3,
                "backoff_base_seconds": 0, "backoff_max_seconds": 0, "max_retry_after_seconds": 300},
    }
    client = LLMClient(config)
    api = FakeAPI(answers)
    client.clients["fake"] = SimpleNamespace(chat=SimpleNamespace(completions=api))
    return client, api


def test_second_call_comes_from_cache(tmp_path, monkeypatch):
    client, api = make_client(tmp_path, monkeypatch, [fake_response("SUPPORTS")])
    first = client.chat("m", MESSAGES, temperature=0)
    second = client.chat("m", MESSAGES, temperature=0)

    assert first["text"] == second["text"] == "SUPPORTS"
    assert not first["cached"] and second["cached"]
    assert len(api.requests) == 1
    assert api.requests[0]["reasoning_effort"] == "low"  # params from config are sent
    assert first["reasoning"] == "thinking..."


def test_retry_after_429(tmp_path, monkeypatch):
    client, api = make_client(tmp_path, monkeypatch, [error_429(2), fake_response("ok")])
    assert client.chat("m", MESSAGES)["text"] == "ok"
    assert len(api.requests) == 2


def test_stop_when_daily_limit_is_reached(tmp_path, monkeypatch):
    client, _ = make_client(tmp_path, monkeypatch, [error_429(3600)])
    with pytest.raises(QuotaExhausted):
        client.chat("m", MESSAGES)
