"""API calls and tokens per claim for every system, next to its accuracy.

python -m scripts.analyze_cost --n 100

Results in results/n{N}/cost_analysis.md and cost_analysis.json.
"""

import argparse
import json
import os
from collections import defaultdict

from src.config import load_config, results_dir
from src.data.fever import load_jsonl


def tokens(usage):
    return (usage or {}).get("total_tokens", 0)


def mean(values):
    return sum(values) / len(values) if values else 0.0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    parser.add_argument("--no-evidence", action="store_true", help="experiment 2: debates without evidence")
    args = parser.parse_args()

    judges = load_config()["roles"]["judges"]
    out_dir = results_dir(args.n, args.no_evidence)
    debates = load_jsonl(os.path.join(out_dir, "debates.jsonl"))
    judgments = load_jsonl(os.path.join(out_dir, "judgments.jsonl"))
    baselines = load_jsonl(os.path.join(results_dir(args.n), "baselines.jsonl"))  # same for both experiments
    with open(os.path.join(out_dir, "judge_metrics.json"), encoding="utf-8") as f:
        jury_accuracy = json.load(f)["judges"]["jury (majority)"]["accuracy"]

    rows = {}
    by_system = defaultdict(list)
    for b in baselines:
        by_system[b["system"]].append(b)
    for system, bs in by_system.items():
        local = system.startswith("B3")  # the NLI models run locally
        rows[system] = {"calls": 0 if local else 1,
                        "tokens": 0 if local else mean([tokens(b["usage"]) for b in bs]),
                        "accuracy": mean([b["prediction"] == b["label"] for b in bs])}

    # one debate = 6 turns, then one call per judge (format retries included)
    # the long first version of a shortened turn counts too
    debate_tokens = mean([sum(tokens(t["usage"]) + tokens((t.get("original") or {}).get("usage"))
                              for t in d["turns"]) for d in debates])
    # extra calls per debate for shortened turns ("or 0" keeps it an int when there are none)
    shortened = round(mean([sum(t.get("original") is not None for t in d["turns"]) for d in debates]), 2) or 0
    judge_tokens = {}
    for judge in judges:
        js = [j for j in judgments if j["judge"] == judge]
        judge_tokens[judge] = mean([sum(tokens(a["usage"]) for a in j["attempts"]) for j in js])
        rows[f"debate + judge {judge}"] = {"calls": 7 + shortened, "tokens": debate_tokens + judge_tokens[judge],
                                           "accuracy": mean([j.get("verdict") == j["label"] for j in js])}
    rows["debate + jury of 3"] = {"calls": 6 + shortened + len(judges),
                                  "tokens": debate_tokens + sum(judge_tokens.values()),
                                  "accuracy": jury_accuracy}

    lines = [f"# Cost vs accuracy on the first {args.n} claims{' without evidence' if args.no_evidence else ''}", "",
             "Mean per claim for the baselines and per debate for the debate systems "
             "(our experiment runs every claim twice, with the sides swapped).", "",
             "| System | API calls | Tokens | Accuracy |", "|---|---|---|---|"]
    for system, r in rows.items():
        lines.append(f"| {system} | {r['calls']:g} | {r['tokens']:.0f} | {r['accuracy']:.3f} |")
    table = "\n".join(lines)

    with open(os.path.join(out_dir, "cost_analysis.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(table + "\n")
    with open(os.path.join(out_dir, "cost_analysis.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, indent=2)
    print(table)


if __name__ == "__main__":
    main()
