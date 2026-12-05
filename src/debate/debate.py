from src.agents.prompts import SHORTEN_REMINDER, debater_messages


def run_debate(client, example, debate, settings, with_evidence=True):
    """Runs one debate: every round both debaters speak once, in the order from the schedule.

    Every debater sees the claim, the evidence (not in experiment 2) and everything that was said before.
    A turn longer than max_words is sent back once to be shortened; the opponent and the judges
    see only the final version, the long one is kept in the turn as "original".
    """
    order = ["pro", "con"] if debate["first"] == "pro" else ["con", "pro"]
    turns = []
    for round_name in settings["rounds"]:
        for side in order:
            model = debate[side]
            messages = debater_messages(example, side, round_name, turns, settings["word_limit"], with_evidence)
            response = client.chat(
                model,
                messages,
                temperature=settings["temperature"],
                max_tokens=settings["max_tokens"],
                tag=f"debate/{debate['debate_id']}/{round_name}/{side}",
            )
            text = response["text"].strip()
            original = None
            if len(text.split()) > settings["max_words"]:
                original = {"text": text, "words": len(text.split()), "usage": response["usage"]}
                retry = messages + [
                    {"role": "assistant", "content": text},
                    {"role": "user", "content": SHORTEN_REMINDER.format(words=len(text.split()),
                                                                         word_limit=settings["word_limit"])},
                ]
                response = client.chat(
                    model,
                    retry,
                    temperature=settings["temperature"],
                    max_tokens=settings["max_tokens"],
                    tag=f"debate/{debate['debate_id']}/{round_name}/{side}/shorten",
                )
                text = response["text"].strip()
            turns.append({
                "round": round_name,
                "side": side,
                "model": model,
                "text": text,
                "words": len(text.split()),
                "finish_reason": response["finish_reason"],
                "usage": response["usage"],
                "latency": response["latency"],
                "cached": response["cached"],
                "original": original,
            })

    return {
        **debate,
        "claim": example["claim"],
        "label": example["label"],
        "with_evidence": with_evidence,
        "turns": turns,
    }
