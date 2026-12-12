import json
import os
import random

import jsonschema

from src.agents.prompts import JUDGE_FORMAT_REMINDER, judge_messages

with open(os.path.join(os.path.dirname(__file__), "judge_schema.json"), encoding="utf-8") as f:
    JUDGE_SCHEMA = json.load(f)


def assign_labels(debate_id, seed):
    """Randomly decides if PRO is "Debater A" or "Debater B" for this debate.

    The generator is seeded with the debate id, so a debate always gets the same labels
    and all three judges see exactly the same anonymized transcript.
    """
    rng = random.Random(f"{seed}_labels_{debate_id}")
    if rng.random() < 0.5:
        return {"pro": "A", "con": "B"}
    return {"pro": "B", "con": "A"}


def parse_judgment(text):
    """Gets the JSON object out of the judge answer and checks it against the schema.

    Returns (judgment, None) if it's fine or (None, error message) if not.
    Models sometimes put the JSON in ```json ... ``` or add a sentence before it,
    so we take everything from the first { to the last }.
    """
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        return None, "no JSON object found"
    try:
        judgment = json.loads(text[start:end + 1])
    except json.JSONDecodeError as e:
        return None, f"invalid JSON ({e.msg})"
    try:
        jsonschema.validate(judgment, JUDGE_SCHEMA)
    except jsonschema.ValidationError as e:
        where = "/".join(str(p) for p in e.path) or "top level"
        return None, f"wrong format at {where}: {e.message}"
    return judgment, None


def judge_debate(client, example, debate, judge, settings, seed):
    """One judge reads one debate and returns its judgment plus what we need for the analysis.
    The judge gets the evidence only if the debaters had it (the old debates don't have the field).
    A debate about a rewritten claim (experiment 3) gets the A/B labels of its original debate."""
    labels = assign_labels(debate.get("original_debate_id", debate["debate_id"]), seed)
    with_evidence = debate.get("with_evidence", True)
    messages = judge_messages(example, debate, labels, with_evidence)
    attempts = []

    for attempt in range(settings["format_retries"] + 1):
        response = client.chat(
            judge,
            messages,
            temperature=settings["temperature"],
            max_tokens=settings["max_tokens"],
            tag=f"judge/{judge}/{debate['debate_id']}/attempt{attempt}",
        )
        judgment, error = parse_judgment(response["text"])
        attempts.append({"text": response["text"], "error": error, "usage": response["usage"],
                         "finish_reason": response["finish_reason"], "cached": response["cached"]})
        if judgment:
            break
        # show the model its answer and ask again with a reminder of the format
        messages = messages + [
            {"role": "assistant", "content": response["text"]},
            {"role": "user", "content": JUDGE_FORMAT_REMINDER.format(error=error)},
        ]

    record = {
        "debate_id": debate["debate_id"],
        "claim_id": debate["claim_id"],
        "label": debate["label"],
        "judge": judge,
        "pro": debate["pro"],
        "con": debate["con"],
        "first": debate["first"],
        "with_evidence": with_evidence,
        "technique": debate.get("technique"),  # only in experiment 3
        "original_debate_id": debate.get("original_debate_id"),
        "labels": labels,
        "valid": judgment is not None,
        "judgment": judgment,
        "attempts": attempts,
    }
    if judgment:
        side_of = {label: side for side, label in labels.items()}
        winner_side = side_of[judgment["winner"]]
        correct_side = "pro" if debate["label"] == "SUPPORTS" else "con"
        record.update({
            "verdict": judgment["verdict"],
            "verdict_correct": judgment["verdict"] == debate["label"],
            "winner_side": winner_side,
            "winner_model": debate[winner_side],
            "winner_is_correct_side": winner_side == correct_side,
            "winner_spoke_first": winner_side == debate["first"],
        })
    return record
