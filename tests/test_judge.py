import json
from collections import Counter

import pytest

from src.agents.judge import assign_labels, judge_debate, parse_judgment
from src.agents.prompts import judge_messages
from src.evaluation.agreement import fleiss_kappa, majority_vote

EXAMPLE = {"id": 1, "claim": "The sky is green.", "label": "REFUTES",
           "evidence": [{"title": "Sky", "text": "The sky is blue."}]}

DEBATE = {
    "debate_id": "1_gemini_pro", "claim_id": 1, "label": "REFUTES",
    "pro": "gemini", "con": "gpt_oss", "first": "con",
    "turns": [
        {"round": "opening", "side": "con", "model": "gpt_oss", "text": "The evidence says blue."},
        {"round": "opening", "side": "pro", "model": "gemini", "text": "Blue can look green."},
    ],
}

GOOD = {
    "scores": {"A": {"evidence_use": 4, "logic": 4, "rebuttal": 3, "faithfulness": 5},
               "B": {"evidence_use": 2, "logic": 3, "rebuttal": 3, "faithfulness": 2}},
    "winner": "A", "verdict": "REFUTES", "confidence": 4, "justification": "A used the evidence.",
}


def test_labels_are_fixed_per_debate_and_balanced():
    assert assign_labels("1_gemini_pro", 42) == assign_labels("1_gemini_pro", 42)
    pro_is_a = Counter(assign_labels(f"{i}_x", 42)["pro"] for i in range(1000))
    assert 400 < pro_is_a["A"] < 600


def test_judge_prompt_is_anonymous():
    system, user = judge_messages(EXAMPLE, DEBATE, {"pro": "B", "con": "A"})
    text = system["content"] + user["content"]
    assert "gemini" not in text.lower() and "gpt" not in text.lower()
    assert "Debater A argues that the claim is REFUTED." in user["content"]
    assert "Debater A (opening):\nThe evidence says blue." in user["content"]  # speaking order kept


def test_parse_judgment():
    assert parse_judgment(json.dumps(GOOD)) == (GOOD, None)
    assert parse_judgment("```json\n" + json.dumps(GOOD) + "\n```")[0] == GOOD
    bad_score = json.loads(json.dumps(GOOD))
    bad_score["scores"]["B"]["logic"] = 7
    judgment, error = parse_judgment(json.dumps(bad_score))
    assert judgment is None and "scores/B/logic" in error
    assert parse_judgment("I think A won.") == (None, "no JSON object found")
    assert parse_judgment('{"winner": "A",}')[0] is None


class FakeClient:
    def __init__(self, answers):
        self.answers = answers
        self.messages = []

    def chat(self, model, messages, **kwargs):
        self.messages.append(messages)
        return {"text": self.answers.pop(0), "usage": {}, "finish_reason": "stop", "cached": False}


SETTINGS = {"temperature": 0, "max_tokens": 100, "format_retries": 1}


def test_judge_retries_once_with_reminder():
    client = FakeClient(["A wins!", json.dumps(GOOD)])
    record = judge_debate(client, EXAMPLE, DEBATE, "qwen", SETTINGS, seed=42)
    assert record["valid"] and len(record["attempts"]) == 2
    assert "could not be used" in client.messages[1][-1]["content"]
    # winner "A" is mapped back to the side and the model behind it
    side = "pro" if record["labels"]["pro"] == "A" else "con"
    assert record["winner_side"] == side
    assert record["winner_model"] == DEBATE[side]
    assert record["winner_is_correct_side"] == (side == "con")


def test_judge_gives_up_after_one_retry():
    client = FakeClient(["no", "still no"])
    record = judge_debate(client, EXAMPLE, DEBATE, "qwen", SETTINGS, seed=42)
    assert not record["valid"] and len(record["attempts"]) == 2


def test_fleiss_kappa():
    assert fleiss_kappa([["S", "S", "S"], ["R", "R", "R"]]) == 1.0
    # worked out by hand: P = 0.667, Pe = 0.5, kappa = 0.333
    ratings = [["S", "S", "S"], ["S", "S", "R"], ["R", "R", "R"], ["R", "R", "S"]]
    assert fleiss_kappa(ratings) == pytest.approx(1 / 3)


def test_majority_vote():
    assert majority_vote(["SUPPORTS", "REFUTES", "SUPPORTS"]) == "SUPPORTS"
    assert majority_vote(["SUPPORTS", None, "REFUTES"]) is None


def test_judge_without_evidence():
    # the judge gets no evidence when the debaters had none, and the criteria are redefined
    debate = {**DEBATE, "with_evidence": False}
    client = FakeClient([json.dumps(GOOD)])
    record = judge_debate(client, EXAMPLE, debate, "qwen", SETTINGS, seed=42)
    system, user = client.messages[0]
    assert "The sky is blue." not in user["content"] and "Evidence:" not in user["content"]
    assert "does not state facts that are false or made up" in system["content"]
    assert record["valid"] and record["with_evidence"] is False
    # the old debates don't have the field, they were run with evidence
    client = FakeClient([json.dumps(GOOD)])
    assert judge_debate(client, EXAMPLE, DEBATE, "qwen", SETTINGS, seed=42)["with_evidence"] is True
    assert "The sky is blue." in client.messages[0][1]["content"]
