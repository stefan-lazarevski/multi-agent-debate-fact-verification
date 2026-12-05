"""Error analysis: which claims go wrong, for which systems, and in which direction.

python -m scripts.analyze_errors --n 100

Results in results/n{N}/error_analysis.md and error_analysis.json.
"""

import argparse
import json
import os

from src.config import load_config, project_path, results_dir
from src.data.fever import load_jsonl
from src.evaluation.errors import (collect_predictions, debate_vs_single, error_summary, hard_claims,
                                   wrong_verdicts_by_wrong_side_model)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    parser.add_argument("--no-evidence", action="store_true", help="experiment 2: debates without evidence")
    args = parser.parse_args()

    config = load_config()
    judges = config["roles"]["judges"]
    debaters = config["roles"]["debaters"]
    out_dir = results_dir(args.n, args.no_evidence)
    judgments = load_jsonl(os.path.join(out_dir, "judgments.jsonl"))
    baselines = load_jsonl(os.path.join(results_dir(args.n), "baselines.jsonl"))  # same for both experiments
    claims = {ex["id"]: ex for ex in load_jsonl(project_path("data/processed/fever_dev_sample.jsonl"))}

    # compare the debate with the single model that had the same information
    single = "B1" if args.no_evidence else "B2"
    items = collect_predictions(judgments, baselines, judges)
    summary = error_summary(items)
    vs_single = {model: debate_vs_single(items, judgments, model, single) for model in judges}
    persuaded_by = wrong_verdicts_by_wrong_side_model(judgments)
    hard = hard_claims(items, skip=("B2_", "B3_") if args.no_evidence else ("B1_",))

    lines = [f"# Error analysis on the first {args.n} claims{' without evidence' if args.no_evidence else ''}", "",
             "False SUPPORTS = gold REFUTES but the system said SUPPORTS (too trusting). "
             "False REFUTES = gold SUPPORTS but the system said REFUTES (too strict). "
             "Judges and the jury give one verdict per debate (2 per claim), baselines one per claim.", "",
             "## Errors per system", "",
             "| System | Items | Errors | False SUPPORTS | False REFUTES | Invalid |",
             "|---|---|---|---|---|---|"]
    for system, s in summary.items():
        lines.append(f"| {system} | {s['items']} | {s['errors']} | {s['false_supports']} | "
                     f"{s['false_refutes']} | {s['invalid']} |")

    alone = "without evidence (B1)" if args.no_evidence else "with the evidence (B2)"
    lines += ["", f"## Debate judge vs the same model alone {alone}", "",
              f"Every debate is paired with the {single} answer of the same model on the same claim.", "",
              f"| Model | Only debate right ({single} said false SUPPORTS) | Only debate right ({single} said false REFUTES) | "
              f"Only {single} right (judge said false SUPPORTS) | Only {single} right (judge said false REFUTES) | Both wrong |",
              "|---|---|---|---|---|---|"]
    for model, c in vs_single.items():
        lines.append(f"| {model} | {c.get('only_debate_right_false_supports', 0)} | "
                     f"{c.get('only_debate_right_false_refutes', 0)} | {c.get('only_single_right_false_supports', 0)} | "
                     f"{c.get('only_single_right_false_refutes', 0)} | {c.get('both_wrong', 0)} |")

    lines += ["", "## Wrong verdicts: who argued the side that persuaded the judge", "",
              "| Judge | " + " | ".join(f"{m} argued the wrong side" for m in debaters) + " |",
              "|---|" + "---|" * len(debaters)]
    for judge in judges:
        c = persuaded_by.get(judge, {})
        lines.append(f"| {judge} | " + " | ".join(str(c.get(m, 0)) for m in debaters) + " |")
    print("\n".join(lines))  # the claim list below can have characters the Windows console can't print

    lines += ["", f"## Hard claims ({len(hard)})", "",
              ("Claims where at least one system without evidence was wrong (B2 and B3 left out). " if args.no_evidence
               else "Claims where at least one system that saw the evidence was wrong (B1 left out). ") +
              "For judges, the debate is given as which model argued PRO.", "",
              "| Claim | Gold | Evidence (start) | Wrong systems |", "|---|---|---|---|"]
    for claim_id, systems in hard.items():
        ex = claims[claim_id]
        evidence = " / ".join(e["text"][:100] for e in ex["evidence"][:2]).replace("|", "/")
        lines.append(f"| {ex['claim']} | {ex['label']} | {evidence} | {len(systems)}: {', '.join(systems)} |")
    table = "\n".join(lines)

    with open(os.path.join(out_dir, "error_analysis.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(table + "\n")
    with open(os.path.join(out_dir, "error_analysis.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"summary": summary, "debate_vs_single": vs_single, "persuaded_by": persuaded_by,
                   "hard_claims": hard}, f, indent=2)
    print(f"\n{len(hard)} hard claims, see {out_dir}/error_analysis.md")


if __name__ == "__main__":
    main()
