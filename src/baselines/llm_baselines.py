from src.agents.prompts import baseline_messages, parse_verdict


def run_llm_baseline(client, example, model, with_evidence, settings):
    """B1 (with_evidence=False): the model only sees the claim.
    B2 (with_evidence=True): the model sees the claim and the gold evidence."""
    name = "B2" if with_evidence else "B1"
    response = client.chat(
        model,
        baseline_messages(example, with_evidence),
        temperature=settings["temperature"],
        max_tokens=settings["max_tokens"],
        tag=f"baseline/{name}/{example['id']}",
    )
    return {
        "claim_id": example["id"],
        "label": example["label"],
        "system": f"{name}_{model}",
        "prediction": parse_verdict(response["text"]),  # None if the answer can't be parsed
        "raw_answer": response["text"],
        "usage": response["usage"],
        "cached": response["cached"],
    }
