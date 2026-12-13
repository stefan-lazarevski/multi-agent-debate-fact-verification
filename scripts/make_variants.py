"""Experiment 3, step 1: rewrites the first N claims with every persuasion technique.

python -m scripts.make_variants --n 10    (pilot)
python -m scripts.make_variants --n 100

The variants go to data/processed/persuasion_variants.jsonl (new ones are added, existing ones
are kept). It also makes two annotation sheets in data/annotations/, one per student, for the
manual label check: every student reads each rewritten claim with its evidence and writes
SUPPORTS, REFUTES or NEI, without seeing the original claim, the gold label or the technique.
Run evaluate_persuasion.py when both sheets are filled.
"""

import argparse
import csv
import json
import logging
import os
import random
import sys
from collections import defaultdict

from src.agents.prompts import format_evidence
from src.config import load_config, project_path
from src.data.fever import load_jsonl
from src.llm import LLMClient, QuotaExhausted
from src.persuasion.rewrite import rewrite_claim
from src.persuasion.variants import SHEET_PATH, VARIANTS_PATH, item_code

SHEET_COLUMNS = ["item", "claim", "evidence", "verdict", "comment"]


def update_sheet(path, variants, seed):
    """Adds the variants that are not in the sheet yet, in random order, and keeps what is
    already there (so filled verdicts are never lost)."""
    rows = []
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    done = {r["item"] for r in rows}
    new = [v for v in variants if item_code(v["id"]) not in done]
    random.Random(f"{seed}_{path}").shuffle(new)
    for v in new:
        rows.append({"item": item_code(v["id"]), "claim": v["claim"], "evidence": format_evidence(v),
                     "verdict": "", "comment": ""})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # utf-8-sig so that Excel shows the special characters correctly
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=SHEET_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return len(new)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    for name in ("httpx", "httpx2"):
        logging.getLogger(name).setLevel(logging.WARNING)

    config = load_config()
    settings = config["persuasion"]
    client = LLMClient(config)
    sample = load_jsonl(project_path("data/processed/fever_dev_sample.jsonl"))[: args.n]

    path = project_path(VARIANTS_PATH)
    variants = {v["id"]: v for v in load_jsonl(path)} if os.path.exists(path) else {}
    stopped = False
    try:
        for i, ex in enumerate(sample, start=1):
            for technique in settings["techniques"]:
                v = rewrite_claim(client, ex, technique, settings)
                variants[v["id"]] = v
            print(f"[{i}/{len(sample)}] {ex['id']} done", flush=True)
    except (QuotaExhausted, RuntimeError) as e:
        print(f"\nStopped: {e}\nRun the script again later, the finished calls are cached.")
        stopped = True

    # same order as the sample, and the techniques in the order of config.yaml
    rank = {ex["id"]: ex["sample_rank"] for ex in load_jsonl(project_path("data/processed/fever_dev_sample.jsonl"))}
    order = settings["techniques"]
    result = sorted(variants.values(), key=lambda v: (rank[v["original_id"]], order.index(v["technique"])))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for v in result:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")

    empty = [v["id"] for v in result if not v["claim"]]
    usable = [v for v in result if v["claim"]]
    for annotator in (1, 2):
        added = update_sheet(project_path(SHEET_PATH.format(annotator)), usable, config["seed"])
        print(f"annotation sheet {annotator}: {added} new items")

    print(f"\n{len(result)} variants in {VARIANTS_PATH}")
    ratios = defaultdict(list)
    for v in usable:
        ratios[v["technique"]].append(v["length_ratio"])
    for technique, values in ratios.items():
        print(f"  {technique}: {len(values)} variants, length vs original {sum(values) / len(values):.2f}x")
    if empty:
        print("empty answers (no variant):", empty)
    if stopped:
        sys.exit(1)  # so a loop that runs the scripts knows it has to try again


if __name__ == "__main__":
    main()
