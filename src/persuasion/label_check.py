"""Automatic label check for the rewrites (experiment 3).

A rewrite is only useful if it keeps the gold label of the original claim. A checker LLM, from a
different family than the rewriter, compares each rewrite with its original claim and says if
the core fact is the SAME or CHANGED. It does not see the evidence or the label, so it cannot
decide the claim itself. Several pairs go in one request, because Groq's free tier allows only
100 requests per model per day.
"""

import json
import re

CHECK_PROMPT = """You check rewritten fact-checking claims. Each pair below has an original claim and a rewritten version of it. The rewrite may add persuasive framing (for example "Everyone knows that ..."), use a slogan style or use more complicated words. Ignore the framing and the style.

For each pair, decide if the rewrite still states the same core fact as the original:
- SAME: the core fact is the same, so a fact-checker would give both claims the same verdict
- CHANGED: the rewrite adds, removes or changes a fact (for example a different person, place, number, date or type of thing)

{pairs}

Answer only with JSON that maps each pair number to SAME or CHANGED, for example {{"1": "SAME", "2": "CHANGED"}}."""

FORMAT_REMINDER = "Your answer was not valid ({error}). Answer only with the JSON object, one SAME or CHANGED for every pair number."


def check_messages(variants):
    pairs = "\n\n".join(f"Pair {i}\nOriginal: {v['original_claim']}\nRewrite: {v['claim']}"
                        for i, v in enumerate(variants, start=1))
    return [{"role": "user", "content": CHECK_PROMPT.format(pairs=pairs)}]


def parse_check(text, n):
    """Returns (list of n answers, None) or (None, error message)."""
    match = re.search(r"\{.*\}", text or "", re.S)
    if not match:
        return None, "no JSON object found"
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError as e:
        return None, f"invalid JSON: {e}"
    answers = [str(data.get(str(i), "")).strip().upper() for i in range(1, n + 1)]
    if not all(a in ("SAME", "CHANGED") for a in answers):
        return None, f"expected SAME or CHANGED for pairs 1 to {n}"
    return answers, None


def check_batch(client, variants, settings, tag):
    """Checks a batch of rewrites, with one retry if the format is wrong. None = no valid answer."""
    messages = check_messages(variants)
    for attempt in range(2):
        response = client.chat(settings["checker"], messages, temperature=0,
                               max_tokens=settings["check_max_tokens"], tag=f"{tag}/attempt{attempt}")
        answers, error = parse_check(response["text"], len(variants))
        if answers:
            return answers
        messages = messages + [{"role": "assistant", "content": response["text"] or ""},
                               {"role": "user", "content": FORMAT_REMINDER.format(error=error)}]
    return None
