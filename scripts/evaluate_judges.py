"""Evaluates the judges on the first N claims.

python -m scripts.evaluate_judges --n 10

For every judge and for the jury (majority vote of the three judges):
- verdict vs gold label: accuracy, precision, recall, macro F1, confusion matrix
- how often the winner was the debater who argued the correct side
- how often the verdict agrees with the side of the winner
Plus the agreement between the judges: Fleiss' kappa (all three) and Cohen's kappa (pairs).

Every debate counts as one item, so 100 claims = 200 debates.
Results go to results/n{N}/judge_metrics.md and judge_metrics.json.
"""

import argparse
import json
import os
from collections import defaultdict

from src.config import load_config, results_dir
from src.data.fever import load_jsonl
from src.evaluation.agreement import fleiss_kappa, majority_vote, pairwise_cohen
from src.evaluation.metrics import evaluate


def rate(values):
    values = list(values)
    return sum(values) / len(values) if values else float("nan")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    parser.add_argument("--no-evidence", action="store_true", help="experiment 2: debates without evidence")
    args = parser.parse_args()

    judges = load_config()["roles"]["judges"]
    out_dir = results_dir(args.n, args.no_evidence)
    judgments = load_jsonl(os.path.join(out_dir, "judgments.jsonl"))

    by_debate = defaultdict(dict)
    for j in judgments:
        by_debate[j["debate_id"]][j["judge"]] = j
    debates = [d for d in by_debate.values() if len(d) == len(judges)]  # only fully judged debates
    gold = [d[judges[0]]["label"] for d in debates]

    rows = {}
    for judge in judges:
        js = [d[judge] for d in debates]
        m = evaluate(gold, [j.get("verdict") for j in js])
        valid = [j for j in js if j["valid"]]
        m["failed_json"] = len(js) - len(valid)
        m["winner_is_correct_side"] = rate(j["winner_is_correct_side"] for j in valid)
        m["verdict_matches_winner"] = rate(
            j["verdict"] == ("SUPPORTS" if j["winner_side"] == "pro" else "REFUTES") for j in valid
        )
        rows[judge] = m

    jury = [majority_vote([d[judge].get("verdict") for judge in judges]) for d in debates]
    rows["jury (majority)"] = evaluate(gold, jury)

    # agreement only on debates where all three judges gave a valid verdict
    complete = [d for d in debates if all(d[judge]["valid"] for judge in judges)]
    verdicts = {judge: [d[judge]["verdict"] for d in complete] for judge in judges}
    winners = {judge: [d[judge]["winner_side"] for d in complete] for judge in judges}
    agreement = {
        "debates": len(complete),
        "verdict_fleiss": fleiss_kappa([[d[judge]["verdict"] for judge in judges] for d in complete]),
        "verdict_cohen": pairwise_cohen(verdicts),
        "winner_fleiss": fleiss_kappa([[d[judge]["winner_side"] for judge in judges] for d in complete]),
        "winner_cohen": pairwise_cohen(winners),
    }

    lines = [
        f"# Judges on the first {args.n} claims{' without evidence' if args.no_evidence else ''} ({len(debates)} debates)",
        "",
        "| Judge | Accuracy | Macro F1 | Failed JSON | Winner argued correct side | Verdict = winner's side |",
        "|---|---|---|---|---|---|",
    ]
    for name, m in rows.items():
        extra = (f"{m['failed_json']} | {m['winner_is_correct_side']:.3f} | {m['verdict_matches_winner']:.3f}"
                 if "failed_json" in m else "- | - | -")
        lines.append(f"| {name} | {m['accuracy']:.3f} | {m['macro_f1']:.3f} | {extra} |")
    lines += [
        "",
        f"## Agreement ({agreement['debates']} debates where all judges answered)",
        "",
        "| | Verdict | Winner |",
        "|---|---|---|",
        f"| Fleiss' kappa (all three) | {agreement['verdict_fleiss']:.3f} | {agreement['winner_fleiss']:.3f} |",
    ]
    for pair in agreement["verdict_cohen"]:
        lines.append(f"| Cohen's kappa, {pair} | {agreement['verdict_cohen'][pair]:.3f} | "
                     f"{agreement['winner_cohen'][pair]:.3f} |")
    table = "\n".join(lines)

    with open(os.path.join(out_dir, "judge_metrics.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(table + "\n")
    with open(os.path.join(out_dir, "judge_metrics.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"judges": rows, "agreement": agreement}, f, indent=2)
    print(table)


if __name__ == "__main__":
    main()
