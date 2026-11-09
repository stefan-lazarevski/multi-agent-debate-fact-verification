"""Makes the claim sample from the raw FEVER files.

Run from the project folder:  python -m scripts.prepare_data

1. load the dev set and keep only SUPPORTS and REFUTES claims
2. shuffle with the seed (balanced, see shuffle_balanced)
3. get the evidence sentences from the wikipedia dump
4. skip claims where some evidence sentence is missing in the dump
5. clean the text and save data/processed/fever_dev_sample.jsonl
"""

import json
import math
import os

from src.config import load_config, project_path
from src.data.clean import clean_text, clean_title
from src.data.fever import get_evidence_sentences, get_evidence_sets, load_jsonl, shuffle_balanced
from src.data.wiki import extract_pages


def make_example(claim, pages):
    """Adds the cleaned evidence text to a claim. Returns None if a sentence is missing."""
    evidence = []
    for page_id, sent_id in get_evidence_sentences(claim):
        raw = pages.get(page_id, {}).get(sent_id, "").strip()
        if not raw:
            return None
        evidence.append({
            "page_id": page_id,
            "title": clean_title(page_id),
            "sentence_id": sent_id,
            "text": clean_text(raw),
            "raw_text": raw,
        })
    if not evidence:
        return None
    return {
        "id": claim["id"],
        "claim": claim["claim"],
        "label": claim["label"],
        "evidence": evidence,
        "evidence_sets": [
            [{"page_id": p, "sentence_id": s} for p, s in ev_set] for ev_set in get_evidence_sets(claim)
        ],
    }


def select_sample(candidates, pages, labels, size):
    """Takes claims in the shuffled order until we have size/2 of each label."""
    per_label = size // len(labels)
    chosen = {label: [] for label in labels}
    skipped = []
    for claim in candidates:
        if len(chosen[claim["label"]]) >= per_label:
            continue
        example = make_example(claim, pages)
        if example is None:
            skipped.append(claim["id"])
        else:
            chosen[claim["label"]].append(example)

    # alternate the labels again so the first 10 / 100 are still balanced
    sample = []
    for items in zip(*chosen.values()):
        sample.extend(items)
    for i, example in enumerate(sample):
        example["sample_rank"] = i
    return sample, skipped


def main():
    config = load_config()
    cfg = config["data"]
    raw_dir = project_path(cfg["raw_dir"])
    out_dir = project_path(cfg["processed_dir"])
    labels = cfg["labels"]
    size = cfg["sample_size"]

    claims = load_jsonl(os.path.join(raw_dir, "shared_task_dev.jsonl"))
    claims = [c for c in claims if c["label"] in labels]
    claims = shuffle_balanced(claims, labels, config["seed"])
    print(f"{len(claims)} claims with labels {labels}")

    # we take a few more candidates than we need in case some evidence is missing
    candidates = claims[: math.ceil(size * cfg["candidate_pool_factor"])]
    page_ids = {page for c in candidates for page, _ in get_evidence_sentences(c)}
    print(f"reading {len(page_ids)} wikipedia pages from the dump...")
    pages = extract_pages(os.path.join(raw_dir, "wiki-pages.zip"), page_ids)
    print(f"found {len(pages)}/{len(page_ids)} pages")

    sample, skipped = select_sample(candidates, pages, labels, size)
    if len(sample) < size:
        raise SystemExit(f"only got {len(sample)} claims, increase candidate_pool_factor in config.yaml")

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "fever_dev_sample.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for example in sample:
            f.write(json.dumps(example, ensure_ascii=False) + "\n")

    n_evidence = [len(e["evidence"]) for e in sample]
    stats = {
        "source": "FEVER v1.0 shared_task_dev.jsonl + wiki-pages",
        "seed": config["seed"],
        "labels": labels,
        "sample_size": len(sample),
        "label_counts": {label: sum(e["label"] == label for e in sample) for label in labels},
        "skipped_missing_evidence": skipped,
        "evidence_sentences_per_claim": {
            "min": min(n_evidence),
            "max": max(n_evidence),
            "mean": round(sum(n_evidence) / len(n_evidence), 2),
        },
    }
    with open(os.path.join(out_dir, "fever_dev_sample_stats.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"saved {len(sample)} claims, {stats['label_counts']}, skipped {len(skipped)}")


if __name__ == "__main__":
    main()
