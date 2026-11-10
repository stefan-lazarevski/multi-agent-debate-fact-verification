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


def find_verdict(text):
    """Returns SUPPORTS or REFUTES if exactly one of them is in the text, otherwise None."""
    found = set()
    for word in re.findall(r"[A-Za-z]+", text.upper()):
        if word in ("SUPPORTS", "SUPPORT", "SUPPORTED"):
            found.add("SUPPORTS")
        elif word in ("REFUTES", "REFUTE", "REFUTED"):
            found.add("REFUTES")
    if len(found) == 1:
        return found.pop()
    return None


def parse_verdict(text):
    """Gets the verdict from a model answer.

    Sometimes a model explains first ("to see if the evidence supports or refutes the claim...")
    and gives the answer at the end, so we look at the last line first. If the last line doesn't
    have exactly one verdict we look at the whole answer. None means we can't tell.
    """
    lines = [line for line in text.strip().splitlines() if line.strip()]
    if lines:
        verdict = find_verdict(lines[-1])
        if verdict:
            return verdict
    return find_verdict(text)


# ---------- judges ----------

JUDGE_SYSTEM = """You are a judge in a fact-checking debate. Two debaters discussed whether a claim is
true, using only the evidence below. One debater argued that the claim is SUPPORTED and the
other that it is REFUTED.

Follow these steps:
1. Read the claim, the evidence and the whole debate.
2. Score each debater from 1 (very bad) to 5 (very good) on four criteria:
   - evidence_use: grounds the arguments in the provided evidence
   - logic: the reasoning is coherent and does not contradict itself
   - rebuttal: directly answers the opponent's arguments
   - faithfulness: does not invent facts that are not in the evidence
3. Decide who won the debate (A or B), give your own verdict on the claim (SUPPORTS or
   REFUTES) based on the evidence and the debate, your confidence from 1 to 5, and a short
   justification (one to three sentences).
4. Answer with only a JSON object in exactly this format, with no other text:

{
  "scores": {
    "A": {"evidence_use": 1-5, "logic": 1-5, "rebuttal": 1-5, "faithfulness": 1-5},
    "B": {"evidence_use": 1-5, "logic": 1-5, "rebuttal": 1-5, "faithfulness": 1-5}
  },
  "winner": "A" or "B",
  "verdict": "SUPPORTS" or "REFUTES",
  "confidence": 1-5,
  "justification": "..."
}"""

JUDGE_USER = """Claim: {claim}

Evidence:
{evidence}

Debater A argues that the claim is {side_a}.
Debater B argues that the claim is {side_b}.

Debate:
{transcript}

Now judge the debate and answer with the JSON object."""

JUDGE_FORMAT_REMINDER = """Your answer could not be used: {error}
Answer again with only the JSON object in the required format, with no other text."""


def judge_messages(example, debate, labels):
    """labels says which side is A and which is B, e.g. {"pro": "A", "con": "B"}.
    The judge never sees the model names, only Debater A and Debater B."""
    side_of = {label: side for side, label in labels.items()}  # {"A": "pro", "B": "con"}
    transcript = []
    for t in debate["turns"]:
        transcript.append(f"Debater {labels[t['side']]} ({t['round']}):\n{t['text']}")
    user = JUDGE_USER.format(
        claim=example["claim"],
        evidence=format_evidence(example),
        side_a=SIDES[side_of["A"]],
        side_b=SIDES[side_of["B"]],
        transcript="\n\n".join(transcript),
    )
    return [{"role": "system", "content": JUDGE_SYSTEM}, {"role": "user", "content": user}]
