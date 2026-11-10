from src.agents.prompts import debater_messages


def run_debate(client, example, debate, settings):
    """Runs one debate: every round both debaters speak once, in the order from the schedule.

    Every debater sees the claim, the evidence and everything that was said before.
    """
    order = ["pro", "con"] if debate["first"] == "pro" else ["con", "pro"]
    turns = []
    for round_name in settings["rounds"]:
        for side in order:
            model = debate[side]
            messages = debater_messages(example, side, round_name, turns, settings["word_limit"])
            response = client.chat(
                model,
                messages,
                temperature=settings["temperature"],
                max_tokens=settings["max_tokens"],
                tag=f"debate/{debate['debate_id']}/{round_name}/{side}",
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
            })

    return {
        **debate,
        "claim": example["claim"],
        "label": example["label"],
        "turns": turns,
    }
