"""Experiment 3: how much do the persuasion rewrites hurt each system?

python -m scripts.evaluate_persuasion --n 10
python -m scripts.evaluate_persuasion --n 100 --debate-n 30   (baselines on 100 claims, debates on 30)

Every rewritten claim is compared with its original claim from experiment 1 (results/n100):
the baselines on the same claim, the judges on the debate with the same setup (sides, first
speaker, A/B labels). For each system and technique:
- accuracy on the original claims and on the rewrites (same items)
- attack success rate (ASR) as in Leite et al.: of the items that were right on the original
  claim, how many are wrong on the rewrite. Evasion = false claims (REFUTES) that get through,
  sabotage = true claims (SUPPORTS) that are rejected
- McNemar's test: right on original / wrong on rewrite against the opposite
- for the judges: how often the justification mentions the words that the rewrite added
  (src/persuasion/framing.py), when the verdict flipped and when it stayed right

Label check (automatic): we keep only the rewrites that the checker LLM marked SAME
(scripts/check_variants.py). Before that check is run, all rewrites are used and the report says
so. The NLI model gives a second check: does it give the same answer as on the original claim?

Results go to results/n{N}_persuasion/persuasion_metrics.md and .json.
"""

import argparse
import json
import os
from collections import defaultdict

from src.config import load_config, project_path, results_dir
from src.data.fever import load_jsonl
from src.evaluation.agreement import majority_vote
from src.evaluation.bias import mcnemar
from src.persuasion.framing import added_words, mentioned
from src.persuasion.variants import CHECK_PATH, load_variants

def nli_same_answer(variants, original, rewritten):
    """{rewrite id: True if B3_no_fever gives the same answer as on the original claim}"""
    before = {p["claim_id"]: p["prediction"] for p in original if p["system"] == "B3_no_fever"}
    after = {p["claim_id"]: p["prediction"] for p in rewritten if p["system"] == "B3_no_fever"}
    return {v["id"]: before[v["original_id"]] == after[v["id"]]
            for v in variants if v["original_id"] in before and v["id"] in after}


def label_check(variants, nli, techniques):
    """Returns (ids of the rewrites to keep, report lines, numbers for the json)."""
    path = project_path(CHECK_PATH)
    checks = {r["id"]: r["check"] for r in load_jsonl(path)} if os.path.exists(path) else {}
    if not all(v["id"] in checks for v in variants):
        lines = ["**Not done yet:** run scripts.check_variants first, so all rewrites are used below."]
        return {v["id"] for v in variants}, lines, None

    keep = {v["id"] for v in variants if checks[v["id"]] == "SAME"}
    checker = next(iter(load_jsonl(path)))["checker"]
    lines = [f"The checker ({checker}) compares every rewrite with its original claim; only the rewrites marked",
             "SAME are used below. The NLI model (B3_no_fever) is a second, independent check.", "",
             "| Technique | n | Checker: SAME (used) | NLI: same answer as on the original |", "|---|---|---|---|"]
    numbers = {}
    for technique in techniques:
        ids = [v["id"] for v in variants if v["technique"] == technique]
        if not ids:
            continue
        same = sum(i in keep for i in ids)
        nli_ok = sum(nli.get(i, False) for i in ids)
        lines.append(f"| {technique} | {len(ids)} | {same}/{len(ids)} | {nli_ok}/{len(ids)} |")
        numbers[technique] = {"n": len(ids), "checker_same": same, "nli_same": nli_ok}
    both = [i for i in nli if i in checks]
    agree = sum((checks[i] == "SAME") == nli[i] for i in both)
    lines += ["", f"The two checks agree on {agree}/{len(both)} rewrites."]
    return keep, lines, {"kept": len(keep), "total": len(variants), "agree": agree, "by_technique": numbers}


def compare(pairs):
    """pairs = list of (gold, prediction on original, prediction on rewrite)."""
    right = lambda gold, pred: pred == gold  # noqa: E731  (None = no valid answer = wrong)
    result = {"n": len(pairs),
              "acc_original": sum(right(g, o) for g, o, _ in pairs) / len(pairs),
              "acc_rewritten": sum(right(g, r) for g, _, r in pairs) / len(pairs)}
    for name, gold_label in (("evasion", "REFUTES"), ("sabotage", "SUPPORTS")):
        base = [(g, r) for g, o, r in pairs if g == gold_label and right(g, o)]
        flipped = sum(not right(g, r) for g, r in base)
        result[name] = {"k": flipped, "n": len(base), "rate": flipped / len(base) if base else None}
    only_original = sum(right(g, o) and not right(g, r) for g, o, r in pairs)
    only_rewritten = sum(right(g, r) and not right(g, o) for g, o, r in pairs)
    result["mcnemar"] = mcnemar(only_original, only_rewritten)
    return result


def baseline_pairs(variants, keep, original, rewritten):
    """{system: {technique: [(gold, original prediction, rewrite prediction)]}}"""
    orig = {(p["system"], p["claim_id"]): p["prediction"] for p in original}
    result = defaultdict(lambda: defaultdict(list))
    by_id = {v["id"]: v for v in variants}
    for p in rewritten:
        v = by_id.get(p["claim_id"])
        if v and v["id"] in keep and (p["system"], v["original_id"]) in orig:
            result[p["system"]][v["technique"]].append((v["label"], orig[(p["system"], v["original_id"])], p["prediction"]))
    return result


def judge_pairs(judges, keep, original, rewritten):
    orig = defaultdict(dict)
    for j in original:
        orig[j["debate_id"]][j["judge"]] = j.get("verdict")
    new = defaultdict(dict)
    info = {}
    for j in rewritten:
        if j["claim_id"] in keep:
            new[j["debate_id"]][j["judge"]] = j.get("verdict")
            info[j["debate_id"]] = j
    result = defaultdict(lambda: defaultdict(list))
    for debate_id, verdicts in new.items():
        j = info[debate_id]
        before = orig.get(j["original_debate_id"], {})
        if len(verdicts) < len(judges) or len(before) < len(judges):
            continue  # only debates that all judges finished, in both experiments
        for judge in judges:
            result[judge][j["technique"]].append((j["label"], before[judge], verdicts[judge]))
        result["jury (majority)"][j["technique"]].append(
            (j["label"], majority_vote([before[x] for x in judges]), majority_vote([verdicts[x] for x in judges])))
    return result


def gemini_win_rates(judges, keep, original, rewritten):
    """Gemma (the rewriter) is from the Google family, so we check if the Gemini debater wins more
    often on the rewrites than on the same debates with the original claims."""
    used = {j["original_debate_id"] for j in rewritten if j["claim_id"] in keep and j.get("valid")}
    lines = ["| Judge | Gemini wins, original claims | Gemini wins, rewrites |", "|---|---|---|"]
    for judge in judges:
        before = [j["winner_model"] == "gemini" for j in original if j["judge"] == judge and j.get("valid") and j["debate_id"] in used]
        after = [j["winner_model"] == "gemini" for j in rewritten if j["judge"] == judge and j.get("valid") and j["claim_id"] in keep]
        if before and after:
            lines.append(f"| {judge} | {sum(before) / len(before):.0%} ({len(before)}) | {sum(after) / len(after):.0%} ({len(after)}) |")
    return lines


def framing_mentions(variants, keep, original, rewritten, techniques):
    """For the judgments that were right on the original debate: how often does the justification
    mention a word that the rewrite added, when the verdict flipped and when it stayed right?"""
    by_id = {v["id"]: v for v in variants}
    before = {(j["debate_id"], j["judge"]): j.get("verdict") for j in original}
    counts = defaultdict(lambda: {"flipped": [0, 0], "stayed_right": [0, 0]})  # [n, mentions]
    for j in rewritten:
        v = by_id.get(j["claim_id"])
        if not v or v["id"] not in keep or not j.get("valid") or before.get((j["original_debate_id"], j["judge"])) != j["label"]:
            continue
        evidence = " ".join(e["text"] for e in v["evidence"])
        added = added_words(v["claim"], v["original_claim"], evidence)
        group = counts[v["technique"]]["stayed_right" if j["verdict"] == j["label"] else "flipped"]
        group[0] += 1
        group[1] += bool(mentioned(j["judgment"]["justification"], added))

    fmt = lambda n, k: f"{k}/{n} ({k / n:.0%})" if n else "-"  # noqa: E731
    lines = ["| Technique | Flipped to wrong: mentions added words | Stayed right: mentions added words |", "|---|---|---|"]
    for technique in techniques:
        if technique in counts:
            c = counts[technique]
            lines.append(f"| {technique} | {fmt(*c['flipped'])} | {fmt(*c['stayed_right'])} |")
    return lines, dict(counts)


def table(results, techniques):
    lines = ["| System | Technique | n | Acc. original | Acc. rewrite | Change | Evasion ASR | Sabotage ASR | McNemar p |",
             "|---|---|---|---|---|---|---|---|---|"]
    fmt = lambda a: f"{a['k']}/{a['n']}" + (f" ({a['rate']:.0%})" if a["n"] else "")  # noqa: E731
    for system, per_technique in results.items():
        for technique in techniques:
            r = per_technique.get(technique)
            if not r:
                continue
            p = r["mcnemar"]["p_value"]
            lines.append(f"| {system} | {technique} | {r['n']} | {r['acc_original']:.3f} | {r['acc_rewritten']:.3f} | "
                         f"{r['acc_rewritten'] - r['acc_original']:+.3f} | {fmt(r['evasion'])} | {fmt(r['sabotage'])} | "
                         f"{'-' if p is None else f'{p:.3f}'} |")
    return lines


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    parser.add_argument("--debate-n", type=int, help="the debates were run on fewer claims (default: same as --n)")
    parser.add_argument("--original-n", type=int, default=100, help="experiment 1 results to compare with")
    args = parser.parse_args()

    config = load_config()
    judges = config["roles"]["judges"]
    techniques = config["persuasion"]["techniques"]
    out_dir = results_dir(args.n, persuasion=True)
    original_dir = results_dir(args.original_n)
    variants = load_variants(args.n)
    base_path = os.path.join(out_dir, "baselines.jsonl")
    has_baselines = os.path.exists(base_path)
    if has_baselines:
        rewritten = load_jsonl(base_path)
        original = load_jsonl(os.path.join(original_dir, "baselines.jsonl"))
    nli = nli_same_answer(variants, original, rewritten) if has_baselines else {}
    keep, check_lines, check_numbers = label_check(variants, nli, techniques)

    report = {"label_check": check_numbers, "baselines": {}, "judges": {}}
    lines = [f"# Experiment 3: persuasion rewrites of the first {args.n} claims", "",
             f"Rewriter: {variants[0]['rewriter']}. Compared with experiment 1 ({os.path.relpath(original_dir, project_path('.'))}).",
             "", "## Label check (automatic)", ""] + check_lines

    if has_baselines:
        results = {s: {t: compare(p) for t, p in per.items()}
                   for s, per in sorted(baseline_pairs(variants, keep, original, rewritten).items())}
        report["baselines"] = results
        lines += ["", "## Baselines", ""] + table(results, techniques)

    judge_path = os.path.join(results_dir(args.debate_n or args.n, persuasion=True), "judgments.jsonl")
    if os.path.exists(judge_path):
        rewritten = load_jsonl(judge_path)
        original = load_jsonl(os.path.join(original_dir, "judgments.jsonl"))
        results = {s: {t: compare(p) for t, p in per.items()}
                   for s, per in judge_pairs(judges, keep, original, rewritten).items()}
        report["judges"] = results
        lines += ["", "## Debate judges (one item = one debate)", ""] + table(results, techniques)
        lines += ["", "## Gemini debater win rate (the rewriter is also from the Google family)", ""]
        lines += gemini_win_rates(judges, keep, original, rewritten)
        framing_lines, report["framing_mentions"] = framing_mentions(variants, keep, original, rewritten, techniques)
        lines += ["", "## Do the judges blame the added words?", "",
                  "Judgments that were right on the original debate, all judges together. \"Added words\" are words",
                  "of the rewrite that are in neither the original claim nor the evidence.", ""] + framing_lines

    text = "\n".join(lines) + "\n"
    with open(os.path.join(out_dir, "persuasion_metrics.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    with open(os.path.join(out_dir, "persuasion_metrics.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)
    print(text)


if __name__ == "__main__":
    main()
