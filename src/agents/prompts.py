import re

# ---------- evidence ----------

def format_evidence(example):
    # we add the page title because many sentences say "he" or "it" instead of the name
    lines = []
    for i, ev in enumerate(example["evidence"], start=1):
        lines.append(f"[{i}] ({ev['title']}) {ev['text']}")
    return "\n".join(lines)


# ---------- debaters ----------

SIDES = {
    "pro": "SUPPORTED",
    "con": "REFUTED",
}

ROUND_INSTRUCTIONS = {
    "opening": "Give your opening statement. Present your strongest arguments based on the evidence.",
    "rebuttal": "Give your rebuttal. Respond directly to your opponent's arguments and point out their weaknesses.",
    "closing": "Give your closing statement. Summarize why your side is right and why your opponent's arguments fail.",
}

DEBATER_SYSTEM = """You are a debater in a fact-checking debate about whether a claim is true.
You are {side_name}. You argue that the claim is {position} by the evidence.
You must argue for this position even if you think it is wrong.

Rules:
- Use only the evidence given to you. Do not use outside knowledge and do not make up facts.
- You can quote the evidence by its number, e.g. [1].
- Keep every turn under {word_limit} words.
- Write only your argument as plain text, without a title."""

DEBATER_TURN = """Claim: {claim}

Evidence:
{evidence}

Debate so far:
{transcript}

Your turn ({side_name}, {round_name}): {instruction}"""


def format_transcript(turns):
    if not turns:
        return "(nothing yet, you speak first)"
    parts = []
    for t in turns:
        parts.append(f"{t['side'].upper()} ({t['round']}):\n{t['text']}")
    return "\n\n".join(parts)


def debater_messages(example, side, round_name, turns, word_limit):
    side_name = side.upper()  # PRO or CON
    system = DEBATER_SYSTEM.format(side_name=side_name, position=SIDES[side], word_limit=word_limit)
    user = DEBATER_TURN.format(
        claim=example["claim"],
        evidence=format_evidence(example),
        transcript=format_transcript(turns),
        side_name=side_name,
        round_name=round_name,
        instruction=ROUND_INSTRUCTIONS[round_name],
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


# ---------- single LLM baselines ----------

# B1: only the claim, the model has to use what it knows
B1_PROMPT = """Is the following claim true or false?

Claim: {claim}

Answer with exactly one word: SUPPORTS if the claim is true, or REFUTES if the claim is false."""

# B2: claim + the same evidence the debaters get
B2_PROMPT = """Decide if the evidence supports or refutes the claim. Use only the evidence.

Claim: {claim}

Evidence:
{evidence}

Answer with exactly one word: SUPPORTS or REFUTES."""


def baseline_messages(example, with_evidence):
    if with_evidence:
        text = B2_PROMPT.format(claim=example["claim"], evidence=format_evidence(example))
    else:
        text = B1_PROMPT.format(claim=example["claim"])
    return [{"role": "user", "content": text}]


def parse_verdict(text):
    """Finds SUPPORTS or REFUTES in the answer. Returns None if there is neither or both."""
    found = set()
    for word in re.findall(r"[A-Za-z]+", text.upper()):
        if word in ("SUPPORTS", "SUPPORT", "SUPPORTED"):
            found.add("SUPPORTS")
        elif word in ("REFUTES", "REFUTE", "REFUTED"):
            found.add("REFUTES")
    if len(found) == 1:
        return found.pop()
    return None
