"""Error analysis: which claims go wrong, for which systems, and in which direction.

python -m scripts.analyze_errors --n 100

Results in results/n{N}/error_analysis.md and error_analysis.json.
"""

import argparse
import json
import os

from src.config import load_config, project_path
from src.data.fever import load_jsonl
from src.evaluation.errors import (collect_predictions, debate_vs_single, error_summary, hard_claims,
                                   wrong_verdicts_by_wrong_side_model)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    args = parser.parse_args()

    config = load_config()
    judges = config["roles"]["judges"]
    debaters = config["roles"]["debaters"]
    out_dir = project_path(f"results/n{args.n}")
    judgments = load_jsonl(os.path.join(out_dir, "judgments.jsonl"))
    baselines = load_jsonl(os.path.join(out_dir, "baselines.jsonl"))
    claims = {ex["id"]: ex for ex in load_jsonl(project_path("data/processed/fever_dev_sample.jsonl"))}

    items = collect_predictions(judgments, baselines, judges)
    summary = error_summary(items)
    vs_single = {model: debate_vs_single(items, judgments, model) for model in judges}
    persuaded_by = wrong_verdicts_by_wrong_side_model(judgments)
    hard = hard_claims(items)

    lines = [f"# Error analysis on the first {args.n} claims", "",
             "False SUPPORTS = gold REFUTES but the system said SUPPORTS (too trusting). "
             "False REFUTES = gold SUPPORTS but the system said REFUTES (too strict). "
             "Judges and the jury give one verdict per debate (2 per claim), baselines one per claim.", "",
             "## Errors per system", "",
             "| System | Items | Errors | False SUPPORTS | False REFUTES | Invalid |",
             "|---|---|---|---|---|---|"]
    for system, s in summary.items():
        lines.append(f"| {system} | {s['items']} | {s['errors']} | {s['false_supports']} | "
                     f"{s['false_refutes']} | {s['invalid']} |")

    lines += ["", "## Debate judge vs the same model alone with the evidence (B2)", "",
              "Every debate is paired with the B2 answer of the same model on the same claim.", "",
              "| Model | Only debate right (B2 said false SUPPORTS) | Only debate right (B2 said false REFUTES) | "
              "Only B2 right (judge said false SUPPORTS) | Only B2 right (judge said false REFUTES) | Both wrong |",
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
              "Claims where at least one system that saw the evidence was wrong (B1 left out). "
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
