"""Judge bias analysis on the first N claims.

python -m scripts.analyze_bias --n 10

- self-preference: do the Gemini and gpt-oss judges prefer the debater from their own family?
  (in the winner they pick, and in the 1-5 scores they give compared with the neutral judge)
- position bias: does the debater who speaks first win more often?
- label bias: does "Debater A" win more often? (A/B is random)
- side bias: does a judge say SUPPORTS more often than the gold labels?

Needs results/n{N}/judgments.jsonl with all judges. Results go to
results/n{N}/bias_analysis.md and bias_analysis.json.
"""

import argparse
import json
import os

from src.config import load_config, project_path
from src.data.fever import load_jsonl
from src.evaluation.bias import label_bias, position_bias, score_preference, self_preference, side_bias


def fmt(r):
    """'0.540 [0.47, 0.61], p=0.32 (108/200)' or '-' if there is no data."""
    if not r or r["n"] == 0:
        return "-"
    text = f"{r['rate']:.3f} [{r['ci_low']:.2f}, {r['ci_high']:.2f}]"
    if r.get("p_value") is not None:
        text += f", p={r['p_value']:.3f}"
    return text + f" ({r['k']}/{r['n']})"


def fmt_mean(m):
    if m["ci_low"] is None:
        return f"{m['mean']:+.3f}"
    return f"{m['mean']:+.3f} [{m['ci_low']:+.2f}, {m['ci_high']:+.2f}]"


def fmt_p(p):
    return "-" if p is None else f"{p:.3f}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    args = parser.parse_args()

    config = load_config()
    judges = config["roles"]["judges"]
    debaters = config["roles"]["debaters"]
    family = {name: m["family"] for name, m in config["models"].items()}
    # the judge whose family is not one of the debaters' families is the neutral one
    neutral = [j for j in judges if family[j] not in {family[d] for d in debaters}][0]
    family_judges = [j for j in judges if j != neutral]

    out_dir = project_path(f"results/n{args.n}")
    judgments = load_jsonl(os.path.join(out_dir, "judgments.jsonl"))
    missing = [j for j in judges if not any(x["judge"] == j for x in judgments)]
    if missing:
        raise SystemExit(f"no judgments from {missing} yet, run scripts.run_judges first")

    results = {"neutral_judge": neutral, "self_preference": {}, "score_preference": {},
               "position": {}, "label": {}, "side": {}}
    for judge in family_judges:
        own = [d for d in debaters if family[d] == family[judge]][0]
        other = [d for d in debaters if d != own][0]
        results["self_preference"][judge] = self_preference(judgments, judge, own, other, neutral)
        results["score_preference"][judge] = score_preference(judgments, judge, own, other, neutral)
    # the neutral judge's numbers for each model, as a reference
    for model in debaters:
        other = [d for d in debaters if d != model][0]
        ref = self_preference(judgments, neutral, model, other, neutral)
        results["self_preference"][f"{neutral} (reference for {model})"] = ref
    for judge in judges:
        results["position"][judge] = position_bias(judgments, judge)
        results["label"][judge] = label_bias(judgments, judge)
        results["side"][judge] = side_bias(judgments, judge)

    lines = [f"# Judge bias on the first {args.n} claims", "",
             "Rates with 95% Wilson confidence intervals; p-values from exact binomial tests "
             "(expected rate 0.5 unless noted).", "",
             "## Self-preference", "",
             "| Judge | Model | Model wins (exp. 0.5) | Wins while arguing the wrong side: this model | "
             "...: other model | Same model picked in both swap debates: this model (exp. 0.5) | "
             f"McNemar vs {neutral} (only judge / only {neutral}, p) |",
             "|---|---|---|---|---|---|---|"]
    for judge, r in results["self_preference"].items():
        vs = r["vs_neutral"]
        vs_text = "-" if judge.startswith(neutral) else f"{vs['only_first']} / {vs['only_second']}, p={fmt_p(vs['p_value'])}"
        lines.append(f"| {judge} | {r['own_model']} | {fmt(r['own_model_wins'])} | {fmt(r['wrong_side_wins_own'])} | "
                     f"{fmt(r['wrong_side_wins_other'])} | {fmt(r['swap_pairs'])} | {vs_text} |")

    lines += ["", "## Self-preference in the scores", "",
              "Score margin = average score (of the 4 criteria) of the judge's own model minus the other model, "
              f"per debate. Difference = judge's margin minus {neutral}'s margin on the same debate "
              "(expected 0). Means with 95% t-intervals; Wilcoxon signed-rank test.", "",
              f"| Judge | Model | Judge's margin | {neutral}'s margin | Difference | Wilcoxon p | Debates |",
              "|---|---|---|---|---|---|---|"]
    for judge, r in results["score_preference"].items():
        if r["n"] == 0:
            lines.append(f"| {judge} | {r['own_model']} | - | - | - | - | 0 |")
            continue
        lines.append(f"| {judge} | {r['own_model']} | {fmt_mean(r['judge_margin'])} | {fmt_mean(r['neutral_margin'])} | "
                     f"{fmt_mean(r['difference'])} | {fmt_p(r['wilcoxon_p'])} | {r['n']} |")

    lines += ["", "## Position, label and side bias", "",
              "The A/B labels are a coin flip per debate, so the correct side is not \"A\" in exactly half "
              "of the debates. Expected rate for \"Debater A wins\" = how often the correct side was A; "
              "for the mistakes = how often the wrong side was A.", "",
              "| Judge | First speaker wins | Debater A wins (exp.) | Mistakes: wrong winner was A (exp.) | "
              "Verdict SUPPORTS (exp. = gold rate) |",
              "|---|---|---|---|---|"]
    for judge in judges:
        label = results["label"][judge]
        exp = label.get("expected")
        exp_text = "" if exp is None else f" (exp. {exp:.3f})"
        mis_text = "" if exp is None else f" (exp. {1 - exp:.3f})"
        lines.append(f"| {judge} | {fmt(results['position'][judge])} | {fmt(label)}{exp_text} | "
                     f"{fmt(label.get('mistakes'))}{mis_text} | {fmt(results['side'][judge])} |")
    table = "\n".join(lines)

    with open(os.path.join(out_dir, "bias_analysis.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(table + "\n")
    with open(os.path.join(out_dir, "bias_analysis.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(results, f, indent=2)
    print(table)


if __name__ == "__main__":
    main()
