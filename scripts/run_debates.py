"""Runs the debates for the first N claims of the sample.

python -m scripts.run_debates --n 10     (pilot)
python -m scripts.run_debates --n 100    (main run)
python -m scripts.run_debates --n 100 --no-evidence    (experiment 2, results/n100_no_evidence)

Every claim is debated twice (the debaters swap sides). All API answers are cached,
so if the script stops because of the daily limit, just run it again later and it
continues where it stopped. The debates are saved in results/n{N}/debates.jsonl.
"""

import argparse
import json
import logging
import os
from collections import defaultdict

from src.config import load_config, project_path, results_dir
from src.data.fever import load_jsonl
from src.debate.debate import run_debate
from src.debate.schedule import make_schedule
from src.llm import LLMClient, QuotaExhausted


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    parser.add_argument("--no-evidence", action="store_true", help="experiment 2: debates without evidence")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    for name in ("httpx", "httpx2"):  # hide the log line for every single HTTP request
        logging.getLogger(name).setLevel(logging.WARNING)

    config = load_config()
    client = LLMClient(config)
    sample = load_jsonl(project_path("data/processed/fever_dev_sample.jsonl"))[: args.n]
    examples = {ex["id"]: ex for ex in sample}
    schedule = make_schedule(sample, config["roles"]["debaters"], config["seed"])

    out_dir = results_dir(args.n, args.no_evidence)
    os.makedirs(out_dir, exist_ok=True)

    debates = []
    try:
        for i, debate in enumerate(schedule, start=1):
            result = run_debate(client, examples[debate["claim_id"]], debate, config["debate"],
                                with_evidence=not args.no_evidence)
            debates.append(result)
            new_calls = sum(not t["cached"] for t in result["turns"])
            print(f"[{i}/{len(schedule)}] {debate['debate_id']} done ({new_calls} new API calls)", flush=True)
    except (QuotaExhausted, RuntimeError) as e:
        # RuntimeError = the request kept failing (e.g. no internet); save what we have anyway
        print(f"\nStopped: {e}")
        print(f"{len(debates)}/{len(schedule)} debates finished, run the script again later.")

    with open(os.path.join(out_dir, "debates.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for d in debates:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")

    # short summary: tokens per model, turn lengths, cut-off answers
    tokens = defaultdict(int)
    words = []
    problems = []
    for d in debates:
        for t in d["turns"]:
            tokens[t["model"]] += t["usage"].get("total_tokens", 0)
            words.append(t["words"])
            if t["finish_reason"] != "stop" or not t["text"]:
                problems.append(f"{d['debate_id']} {t['round']} {t['side']}: finish={t['finish_reason']}, words={t['words']}")

    print(f"\nsaved {len(debates)} debates to {out_dir}")
    if words:
        print(f"words per turn: min {min(words)}, max {max(words)}, mean {sum(words) / len(words):.0f}")
    print("tokens per model:", dict(tokens))
    if problems:
        print(f"{len(problems)} turns were cut off or empty:")
        for p in problems[:20]:
            print("  ", p)


if __name__ == "__main__":
    main()
