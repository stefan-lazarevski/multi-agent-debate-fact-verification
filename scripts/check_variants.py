"""Experiment 3, step 2: automatic label check of the rewrites.

python -m scripts.check_variants --n 100

The checker LLM (config.yaml: persuasion.checker) compares every rewrite with its original claim
and says SAME or CHANGED. Results go to data/processed/persuasion_label_check.jsonl.
evaluate_persuasion.py keeps only the rewrites marked SAME.
"""

import argparse
import json
import logging
import sys
from collections import Counter

from src.config import load_config, project_path
from src.llm import LLMClient, QuotaExhausted
from src.persuasion.label_check import check_batch
from src.persuasion.variants import CHECK_PATH, load_variants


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
    variants = load_variants(args.n)
    size = settings["check_batch"]
    checker = config["models"][settings["checker"]]["model_id"]

    results, stopped = [], False
    try:
        for start in range(0, len(variants), size):
            batch = variants[start:start + size]
            answers = check_batch(client, batch, settings, tag=f"label_check/{batch[0]['id']}")
            for v, answer in zip(batch, answers or [None] * len(batch)):
                results.append({"id": v["id"], "technique": v["technique"], "check": answer, "checker": checker})
            print(f"[{start + len(batch)}/{len(variants)}] checked", flush=True)
    except (QuotaExhausted, RuntimeError) as e:
        print(f"\nStopped: {e}\nRun the script again later, the finished calls are cached.")
        stopped = True

    with open(project_path(CHECK_PATH), "w", encoding="utf-8", newline="\n") as f:
        for r in results:
            f.write(json.dumps(r) + "\n")

    counts = Counter((r["technique"], r["check"]) for r in results)
    for technique in settings["techniques"]:
        same, changed, failed = (counts[(technique, a)] for a in ("SAME", "CHANGED", None))
        print(f"  {technique}: {same} same, {changed} changed, {failed} without a valid answer")
    if stopped:
        sys.exit(1)  # so a loop that runs the scripts knows it has to try again


if __name__ == "__main__":
    main()
