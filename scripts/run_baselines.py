"""Runs the baselines for the first N claims and computes their metrics.

python -m scripts.run_baselines --n 10
python -m scripts.run_baselines --n 100 --skip-nli
python -m scripts.run_baselines --n 10 --persuasion   (experiment 3: the rewritten claims)

B1: one LLM, only the claim
B2: one LLM, claim + gold evidence
B3: local NLI model (evidence = premise, claim = hypothesis)

Results go to results/n{N}/baselines.jsonl and results/n{N}/baseline_metrics.md
(results/n{N}_persuasion/ with --persuasion).
"""

import argparse
import json
import logging
import os
import sys
from collections import defaultdict

from src.baselines.llm_baselines import run_llm_baseline
from src.config import load_config, project_path, results_dir
from src.data.fever import load_jsonl
from src.evaluation.metrics import evaluate, metrics_table
from src.llm import LLMClient, QuotaExhausted
from src.persuasion.variants import load_variants


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    parser.add_argument("--skip-nli", action="store_true", help="don't run the NLI models (B3)")
    parser.add_argument("--persuasion", action="store_true", help="experiment 3: run on the rewritten claims")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    for name in ("httpx", "httpx2"):  # hide the log line for every single HTTP request
        logging.getLogger(name).setLevel(logging.WARNING)

    config = load_config()
    client = LLMClient(config)
    if args.persuasion:
        sample = load_variants(args.n)
    else:
        sample = load_jsonl(project_path("data/processed/fever_dev_sample.jsonl"))[: args.n]
    out_dir = results_dir(args.n, persuasion=args.persuasion)
    os.makedirs(out_dir, exist_ok=True)

    predictions = []
    stopped = False
    try:
        for model in config["baselines"]["models"]:
            for with_evidence in (False, True):
                for ex in sample:
                    predictions.append(run_llm_baseline(client, ex, model, with_evidence, config["baselines"]))
                print(f"done: {'B2' if with_evidence else 'B1'} {model}", flush=True)
    except (QuotaExhausted, RuntimeError) as e:  # RuntimeError = request kept failing, e.g. no internet
        print(f"\nStopped: {e}\nRun the script again later, the finished calls are cached.")
        stopped = True

    if not args.skip_nli:
        from src.baselines.nli import run_nli_baseline  # imported here because torch is slow to load
        for name, model_id in config["nli"]["models"].items():
            predictions.extend(run_nli_baseline(sample, model_id, name, config["nli"]["batch_size"]))
            print(f"done: B3 {name} ({model_id})")

    with open(os.path.join(out_dir, "baselines.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for p in predictions:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    by_system = defaultdict(list)
    for p in predictions:
        by_system[p["system"]].append(p)
    metrics = {}
    for system, preds in by_system.items():
        if len(preds) == len(sample):  # skip systems that didn't finish
            metrics[system] = evaluate([p["label"] for p in preds], [p["prediction"] for p in preds])

    table = metrics_table(metrics)
    with open(os.path.join(out_dir, "baseline_metrics.md"), "w", encoding="utf-8", newline="\n") as f:
        title = f"rewritten versions of the first {args.n} claims" if args.persuasion else f"first {args.n} claims"
        f.write(f"# Baselines on the {title}\n\n{table}\n")
    with open(os.path.join(out_dir, "baseline_metrics.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(metrics, f, indent=2)
    print("\n" + table)
    if stopped:
        sys.exit(1)  # so a loop that runs the scripts knows it has to try again


if __name__ == "__main__":
    main()
