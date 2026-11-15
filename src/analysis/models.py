import torch
from transformers import AutoModel, AutoModelForSequenceClassification, AutoTokenizer

from src.baselines.nli import find_label_ids


def embed(texts, model_id, batch_size=16):
    """Sentence embeddings with mean pooling, normalized, so cosine similarity = dot product."""
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModel.from_pretrained(model_id)
    model.eval()
    vectors = []
    for start in range(0, len(texts), batch_size):
        inputs = tokenizer(texts[start:start + batch_size], truncation=True, max_length=256,
                           padding=True, return_tensors="pt")
        with torch.no_grad():
            tokens = model(**inputs).last_hidden_state
        mask = inputs["attention_mask"].unsqueeze(-1).float()
        mean = (tokens * mask).sum(dim=1) / mask.sum(dim=1)  # padding tokens don't count
        vectors.append(torch.nn.functional.normalize(mean, dim=-1))
    return torch.cat(vectors)


def cosine(a, b):
    return float((a * b).sum())


def stance_scores(premises, hypotheses, model_id, batch_size=8):
    """NLI stance of each turn (premise) towards the claim (hypothesis):
    P(entailment) - P(contradiction), from -1 (says false) to +1 (says true)."""
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForSequenceClassification.from_pretrained(model_id)
    model.eval()
    ids = find_label_ids(model)
    scores = []
    for start in range(0, len(premises), batch_size):
        inputs = tokenizer(premises[start:start + batch_size], hypotheses[start:start + batch_size],
                           truncation="only_first", max_length=512, padding=True, return_tensors="pt")
        with torch.no_grad():
            probs = torch.softmax(model(**inputs).logits, dim=-1)
        for p in probs:
            scores.append(p[ids["entailment"]].item() - p[ids["contradiction"]].item())
    return scores
