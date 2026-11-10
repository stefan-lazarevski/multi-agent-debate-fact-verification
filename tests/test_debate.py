from collections import Counter

from src.agents.prompts import debater_messages, parse_verdict
from src.debate.schedule import make_schedule
from src.evaluation.metrics import evaluate


def make_sample(n):
    # alternating labels like the real sample
    return [{"id": 100 + i, "label": "SUPPORTS" if i % 2 == 0 else "REFUTES", "claim": f"claim {i}",
             "evidence": [{"title": "Page", "text": "Some evidence."}]} for i in range(n)]


def test_schedule_swaps_sides():
    debates = make_schedule(make_sample(4), ["gemini", "gpt_oss"], seed=42)
    assert len(debates) == 8
    first_claim = [d for d in debates if d["claim_id"] == 100]
    assert {(d["pro"], d["con"]) for d in first_claim} == {("gemini", "gpt_oss"), ("gpt_oss", "gemini")}


def test_schedule_speaking_order_is_balanced():
    debates = make_schedule(make_sample(100), ["gemini", "gpt_oss"], seed=42)
    for pro in ("gemini", "gpt_oss"):
        firsts = Counter(d["first"] for d in debates if d["pro"] == pro)
        assert firsts["pro"] == firsts["con"] == 50


def test_schedule_same_for_pilot_and_full_run():
    full = make_schedule(make_sample(200), ["gemini", "gpt_oss"], seed=42)
    pilot = make_schedule(make_sample(10), ["gemini", "gpt_oss"], seed=42)
    assert pilot == full[:len(pilot)]


def test_debater_prompt():
    example = make_sample(1)[0]
    turns = [{"side": "pro", "round": "opening", "text": "It is true."}]
    system, user = debater_messages(example, "con", "opening", turns, 150)
    assert "REFUTED" in system["content"] and "150 words" in system["content"]
    assert "PRO (opening):\nIt is true." in user["content"]
    assert "[1] (Page) Some evidence." in user["content"]


def test_parse_verdict():
    assert parse_verdict("SUPPORTS") == "SUPPORTS"
    assert parse_verdict("**Refutes**.") == "REFUTES"
    assert parse_verdict("The claim is supported.") == "SUPPORTS"
    assert parse_verdict("SUPPORTS or REFUTES") is None
    assert parse_verdict("I don't know") is None
    # explanation first, answer on the last line
    assert parse_verdict("To see if the evidence supports or refutes the claim...\n\nREFUTES") == "REFUTES"


def test_metrics_count_invalid_as_wrong():
    m = evaluate(["SUPPORTS", "REFUTES", "SUPPORTS", "REFUTES"], ["SUPPORTS", "REFUTES", None, "SUPPORTS"])
    assert m["accuracy"] == 0.5
    assert m["invalid"] == 1
    assert m["confusion_matrix"] == [[1, 0, 1], [1, 1, 0]]
