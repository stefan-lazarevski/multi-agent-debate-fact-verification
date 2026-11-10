import os

# on Windows the huggingface cache can't use symlinks without admin rights, it still works
# but prints a long warning for every file
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import torch  # noqa: E402
from transformers import AutoModelForSequenceClassification, AutoTokenizer  # noqa: E402

# B3: a classic NLI model. The evidence is the premise and the claim is the hypothesis.
# NLI models have 3 classes (entailment, neutral, contradiction) but our task has only 2,
# so we compare only entailment and contradiction and ignore neutral:
#   entailment > contradiction  ->  SUPPORTS
#   otherwise                   ->  REFUTES
# The neutral probability is still saved so we can see how unsure the model was.


def make_premise(example):
    return " ".join(f"{ev['title']}: {ev['text']}" for ev in example["evidence"])


def find_label_ids(model):
    ids = {}
    for i, name in model.config.id2label.items():
        name = name.lower()
        for label in ("entailment", "neutral", "contradiction"):
            if name.startswith(label[:7]):  # some models use "entail" or "contradict"
                ids[label] = int(i)
    if "entailment" not in ids or "contradiction" not in ids:
        raise ValueError(f"unexpected labels in the model: {model.config.id2label}")
    return ids


def run_nli_baseline(examples, model_id, name, batch_size=8):
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForSequenceClassification.from_pretrained(model_id)
    model.eval()
    label_ids = find_label_ids(model)

    results = []
    for start in range(0, len(examples), batch_size):
        batch = examples[start:start + batch_size]
        inputs = tokenizer(
            [make_premise(ex) for ex in batch],
            [ex["claim"] for ex in batch],
            truncation="only_first",  # if it's too long we cut the evidence, never the claim
            max_length=512,
            padding=True,
            return_tensors="pt",
        )
        with torch.no_grad():
            probs = torch.softmax(model(**inputs).logits, dim=-1)

        for ex, p in zip(batch, probs):
            p_ent = p[label_ids["entailment"]].item()
            p_con = p[label_ids["contradiction"]].item()
            p_neu = p[label_ids["neutral"]].item() if "neutral" in label_ids else None
            results.append({
                "claim_id": ex["id"],
                "label": ex["label"],
                "system": f"B3_{name}",
                "prediction": "SUPPORTS" if p_ent > p_con else "REFUTES",
                "probs": {"entailment": round(p_ent, 4), "neutral": p_neu and round(p_neu, 4),
                          "contradiction": round(p_con, 4)},
            })
    return results
