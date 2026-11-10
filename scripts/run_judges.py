"""Every judge reads every debate of the first N claims.

python -m scripts.run_judges --n 10
python -m scripts.run_judges --n 100

Needs results/n{N}/debates.jsonl from run_debates.py. Like the other scripts it uses the
cache, so it can be stopped and started again. Results go to results/n{N}/judgments.jsonl.
"""

import argparse
import json
import logging
import os
from collections import Counter

from src.agents.judge import judge_debate
from src.config import load_config, project_path
from src.data.fever import load_jsonl
from src.llm import LLMClient, QuotaExhausted


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    for name in ("httpx", "httpx2"):
        logging.getLogger(name).setLevel(logging.WARNING)

    config = load_config()
    client = LLMClient(config)
    out_dir = project_path(f"results/n{args.n}")
    examples = {ex["id"]: ex for ex in load_jsonl(project_path("data/processed/fever_dev_sample.jsonl"))}
    debates = load_jsonl(os.path.join(out_dir, "debates.jsonl"))
    expected = 2 * args.n
    if len(debates) < expected:
        print(f"warning: only {len(debates)}/{expected} debates are finished, judging only those")

    judgments = []
    try:
        for i, debate in enumerate(debates, start=1):
            for judge in config["roles"]["judges"]:
                judgments.append(judge_debate(client, examples[debate["claim_id"]], debate, judge,
                                              config["judging"], config["seed"]))
            print(f"[{i}/{len(debates)}] {debate['debate_id']} judged", flush=True)
    except QuotaExhausted as e:
        print(f"\nStopped: {e}\nRun the script again later, the finished calls are cached.")

    with open(os.path.join(out_dir, "judgments.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for j in judgments:
            f.write(json.dumps(j, ensure_ascii=False) + "\n")

    print(f"\nsaved {len(judgments)} judgments to {out_dir}")
    valid = Counter(j["judge"] for j in judgments if j["valid"])
    retried = Counter(j["judge"] for j in judgments if len(j["attempts"]) > 1)
    total = Counter(j["judge"] for j in judgments)
    for judge in total:
        print(f"{judge}: {valid[judge]}/{total[judge]} valid, {retried[judge]} needed the format reminder")


if __name__ == "__main__":
    main()
