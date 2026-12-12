"""Every judge reads every debate of the first N claims.

python -m scripts.run_judges --n 10
python -m scripts.run_judges --n 100
python -m scripts.run_judges --n 100 --judges gemini qwen   (only some judges)
python -m scripts.run_judges --n 100 --no-evidence   (experiment 2, the judges get no evidence either)
python -m scripts.run_judges --n 10 --persuasion   (experiment 3, the debates about the rewritten claims)

Needs results/n{N}/debates.jsonl from run_debates.py. Like the other scripts it uses the
cache, so it can be stopped and started again. Results go to results/n{N}/judgments.jsonl.
"""

import argparse
import json
import logging
import os
import sys
from collections import Counter

from src.agents.judge import judge_debate
from src.config import load_config, project_path, results_dir
from src.data.fever import load_jsonl
from src.llm import LLMClient, QuotaExhausted
from src.persuasion.variants import load_variants


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    parser.add_argument("--no-evidence", action="store_true", help="experiment 2: debates without evidence")
    parser.add_argument("--persuasion", action="store_true", help="experiment 3: debates about the rewritten claims")
    parser.add_argument("--judges", nargs="+", help="run only these judges (default: all from config.yaml)")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    for name in ("httpx", "httpx2"):
        logging.getLogger(name).setLevel(logging.WARNING)

    config = load_config()
    client = LLMClient(config)
    out_dir = results_dir(args.n, args.no_evidence, args.persuasion)
    examples = {ex["id"]: ex for ex in load_jsonl(project_path("data/processed/fever_dev_sample.jsonl"))}
    if args.persuasion:
        examples.update({v["id"]: v for v in load_variants(args.n)})
    debates = load_jsonl(os.path.join(out_dir, "debates.jsonl"))
    expected = 2 * args.n * (len(config["persuasion"]["debate_techniques"]) if args.persuasion else 1)
    if len(debates) < expected:
        print(f"warning: only {len(debates)}/{expected} debates are finished, judging only those")

    # gpt-oss has a small daily token limit on Groq, so it can be useful to run the other
    # judges first. The output file only has the judges of this run, so at the end run it
    # once without --judges: everything that is already done comes from the cache.
    run_now = args.judges or config["roles"]["judges"]

    judgments = []
    stopped = False
    try:
        for i, debate in enumerate(debates, start=1):
            for judge in run_now:
                judgments.append(judge_debate(client, examples[debate["claim_id"]], debate, judge,
                                              config["judging"], config["seed"]))
            print(f"[{i}/{len(debates)}] {debate['debate_id']} judged", flush=True)
    except (QuotaExhausted, RuntimeError) as e:  # RuntimeError = request kept failing, e.g. no internet
        print(f"\nStopped: {e}\nRun the script again later, the finished calls are cached.")
        stopped = True

    with open(os.path.join(out_dir, "judgments.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for j in judgments:
            f.write(json.dumps(j, ensure_ascii=False) + "\n")

    print(f"\nsaved {len(judgments)} judgments to {out_dir}")
    valid = Counter(j["judge"] for j in judgments if j["valid"])
    retried = Counter(j["judge"] for j in judgments if len(j["attempts"]) > 1)
    total = Counter(j["judge"] for j in judgments)
    for judge in total:
        print(f"{judge}: {valid[judge]}/{total[judge]} valid, {retried[judge]} needed the format reminder")
    if stopped:
        sys.exit(1)  # so a loop that runs the scripts knows it has to try again


if __name__ == "__main__":
    main()
