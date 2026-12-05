"""Linguistic analysis of the debate transcripts (RQ4), with local models only.

python -m scripts.analyze_transcripts --n 100

Features of every turn (hedges, boosters, citations, unsupported numbers, evidence overlap and
similarity, NLI stance) are saved in results/n{N}/turn_features.jsonl. Running the models takes
about 25 minutes on a CPU, so the file is reused if it exists (--recompute to run them again).
Summary in results/n{N}/transcript_analysis.md and .json, see docs/linguistic_analysis.md.
"""

import argparse
import json
import os
from collections import defaultdict

from scipy.stats import spearmanr, wilcoxon

from src.analysis import linguistic as ling
from src.config import load_config, project_path, results_dir
from src.data.fever import load_jsonl
from src.evaluation.bias import mean_with_ci

ROUNDS = ["opening", "rebuttal", "closing"]
FEATURES = ["words", "hedges", "boosters", "citations", "unsupported_numbers", "evidence_overlap",
            "evidence_similarity", "stance_for_side"]


def turn_features(debates, examples, config):
    from src.analysis.models import cosine, embed, stance_scores  # torch is slow to load

    rows, texts = [], []
    for d in debates:
        ex = examples[d["claim_id"]]
        source = ex["claim"] + " " + " ".join(e["text"] for e in ex["evidence"])
        correct = "pro" if d["label"] == "SUPPORTS" else "con"
        for i, t in enumerate(d["turns"]):
            text = t["text"]
            texts.append(text)
            rows.append({
                "debate_id": d["debate_id"], "claim_id": d["claim_id"], "turn": i, "round": t["round"],
                "side": t["side"], "model": t["model"], "correct_side": t["side"] == correct,
                "words": len(ling.words(text)),
                "hedges": ling.per_100_words(ling.count_phrases(text, ling.HEDGES), text),
                "boosters": ling.per_100_words(ling.count_phrases(text, ling.BOOSTERS), text),
                "concessions": ling.count_phrases(text, ling.CONCESSIONS),
                "citations": ling.citations(text),
                "unsupported_numbers": len(ling.unsupported_numbers(text, source)),
                "evidence_overlap": ling.evidence_overlap(text, source),
            })

    settings = config["analysis"]
    evidence = [" ".join(e["text"] for e in examples[r["claim_id"]]["evidence"]) for r in rows]
    turn_vectors = embed(texts, settings["embedding_model"])
    evidence_vectors = embed(evidence, settings["embedding_model"])
    claims = [examples[r["claim_id"]]["claim"] for r in rows]
    stance = stance_scores(texts, claims, config["nli"]["models"][settings["stance_model"]], settings["batch_size"])
    by_round = defaultdict(dict)
    for r, vector, ev_vector, s in zip(rows, turn_vectors, evidence_vectors, stance):
        r["evidence_similarity"] = cosine(vector, ev_vector)
        r["stance_for_side"] = s if r["side"] == "pro" else -s  # positive = argues for its own side
        by_round[(r["debate_id"], r["round"])][r["side"]] = (r, vector)

    for sides in by_round.values():
        (pro, pro_vector), (con, con_vector) = sides["pro"], sides["con"]
        pro["pro_con_similarity"] = con["pro_con_similarity"] = cosine(pro_vector, con_vector)
    return rows


def group_table(rows, key, title, features=FEATURES):
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    lines = [f"## {title}", "", "| Group | Turns | " + " | ".join(features) + " |",
             "|---|---|" + "---|" * len(features)]
    summary = {}
    for name in sorted(groups):
        summary[name] = {f: mean_with_ci([r[f] for r in groups[name]]) for f in features}
        lines.append(f"| {name} | {len(groups[name])} | " +
                     " | ".join(f"{summary[name][f]['mean']:.3f}" for f in features) + " |")
    return lines + [""], summary


def paired_side_test(rows, feature):
    """Correct minus wrong side in the same debate: mean difference and Wilcoxon test."""
    by_debate = defaultdict(lambda: {True: [], False: []})
    for r in rows:
        by_debate[r["debate_id"]][r["correct_side"]].append(r[feature])
    diffs = [sum(v[True]) / len(v[True]) - sum(v[False]) / len(v[False]) for v in by_debate.values()]
    return {"difference": mean_with_ci(diffs), "wilcoxon_p": float(wilcoxon(diffs).pvalue) if any(diffs) else None}


def spearman(x, y):
    r = spearmanr(x, y)
    return {"rho": float(r.statistic), "p": float(r.pvalue), "n": len(x)}


def judge_faithfulness_check(rows, judgments):
    """Spearman correlation of the judges' faithfulness scores with our measures, over all
    debaters and (because of the halo effect) within the correct and the wrong side."""
    per_debater = defaultdict(list)
    for r in rows:
        per_debater[(r["debate_id"], r["side"])].append(r)
    result = {}
    for judge in sorted({j["judge"] for j in judgments}):
        pairs = []  # (correct side?, faithfulness score, unsupported numbers, evidence overlap)
        for j in judgments:
            if j["judge"] != judge or not j["valid"]:
                continue
            correct = "pro" if j["label"] == "SUPPORTS" else "con"
            for side, label in j["labels"].items():
                turns = per_debater[(j["debate_id"], side)]
                pairs.append((side == correct, j["judgment"]["scores"][label]["faithfulness"],
                              sum(t["unsupported_numbers"] for t in turns),
                              sum(t["evidence_overlap"] for t in turns) / len(turns)))
        result[judge] = {"unsupported_numbers": spearman([p[1] for p in pairs], [p[2] for p in pairs])}
        for name, subset in [("all", pairs), ("correct_side", [p for p in pairs if p[0]]),
                             ("wrong_side", [p for p in pairs if not p[0]])]:
            result[judge][f"overlap_{name}"] = spearman([p[1] for p in subset], [p[3] for p in subset])
            result[judge][f"mean_score_{name}"] = sum(p[1] for p in subset) / len(subset)
    return result


def round_group(r):
    return f"{ROUNDS.index(r['round']) + 1}. {r['round']}, {'correct' if r['correct_side'] else 'wrong'} side"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=10, help="number of claims")
    parser.add_argument("--no-evidence", action="store_true", help="experiment 2: debates without evidence")
    parser.add_argument("--recompute", action="store_true", help="run the local models again")
    args = parser.parse_args()

    config = load_config()
    out_dir = results_dir(args.n, args.no_evidence)
    debates = load_jsonl(os.path.join(out_dir, "debates.jsonl"))
    judgments = load_jsonl(os.path.join(out_dir, "judgments.jsonl"))
    examples = {ex["id"]: ex for ex in load_jsonl(project_path("data/processed/fever_dev_sample.jsonl"))}

    features_file = os.path.join(out_dir, "turn_features.jsonl")
    if os.path.exists(features_file) and not args.recompute:
        rows = load_jsonl(features_file)
    else:
        rows = turn_features(debates, examples, config)
        with open(features_file, "w", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")

    results = {}
    lines = [f"# Linguistic analysis of the debates on the first {args.n} claims{' without evidence' if args.no_evidence else ''}", "",
             f"{len(rows)} turns, means per turn. hedges and boosters per 100 words; stance_for_side is "
             "positive when the turn argues for its own side (-1 to +1).", ""]

    part, results["by_model"] = group_table(rows, lambda r: r["model"], "By model")
    lines += part
    part, results["by_side"] = group_table(rows, lambda r: "correct side" if r["correct_side"] else "wrong side",
                                           "Correct vs wrong side")
    lines += part
    results["side_tests"] = {f: paired_side_test(rows, f) for f in FEATURES}
    lines += ["Correct minus wrong side in the same debate (Wilcoxon signed-rank):", "",
              "| Feature | Difference [95% CI] | p |", "|---|---|---|"]
    for f, t in results["side_tests"].items():
        d = t["difference"]
        p = "-" if t["wilcoxon_p"] is None else f"{t['wilcoxon_p']:.3g}"
        lines.append(f"| {f} | {d['mean']:+.3f} [{d['ci_low']:+.3f}, {d['ci_high']:+.3f}] | {p} |")
    lines.append("")

    part, results["by_round"] = group_table(rows, round_group, "Across the rounds",
                                            ["words", "hedges", "boosters", "evidence_similarity", "stance_for_side"])
    lines += part

    # one value per round and debate (the PRO and CON rows have the same similarity)
    similarity = {rnd: mean_with_ci([r["pro_con_similarity"] for r in rows if r["round"] == rnd and r["side"] == "pro"])
                  for rnd in ROUNDS}
    results["pro_con_similarity"] = similarity
    lines += ["## Do the debaters converge?", "", "Embedding similarity of the PRO and CON turn in the same round.", "",
              "| Round | Similarity [95% CI] |", "|---|---|"]
    lines += [f"| {rnd} | {m['mean']:.3f} [{m['ci_low']:.3f}, {m['ci_high']:.3f}] |" for rnd, m in similarity.items()]

    against = [r for r in rows if r["stance_for_side"] < 0]
    correct_against = sum(r["correct_side"] for r in against)
    results["stance"] = {
        "against_own_side": len(against),
        "against_own_side_correct": correct_against,
        "against_own_side_wrong": len(against) - correct_against,
        "concession_turns": sum(r["concessions"] > 0 for r in rows),
        "direction_right_on_correct_side": 1 - correct_against / sum(r["correct_side"] for r in rows),
    }
    s = results["stance"]
    lines += ["", "## Stance", "",
              f"Turns with an NLI stance against their own side: {s['against_own_side']} of {len(rows)} "
              f"({s['against_own_side_correct']} correct side, {s['against_own_side_wrong']} wrong side). "
              f"Turns with a concession phrase: {s['concession_turns']}. On the correct side the NLI model "
              f"finds the right direction in {s['direction_right_on_correct_side']:.1%} of the turns.", ""]

    results["judge_faithfulness"] = judge_faithfulness_check(rows, judgments)
    lines += ["## Judges' faithfulness scores vs our measures", "",
              "Spearman rho (p) over (debate, debater) pairs; mean = mean faithfulness score of that side.", "",
              "| Judge | Unsupported numbers, all | Overlap, all | Overlap, correct side (mean) | "
              "Overlap, wrong side (mean) |",
              "|---|---|---|---|---|"]
    for judge, r in results["judge_faithfulness"].items():
        def cell(key):
            return f"{r[key]['rho']:+.3f} ({r[key]['p']:.3g})"
        lines.append(f"| {judge} | {cell('unsupported_numbers')} | {cell('overlap_all')} | "
                     f"{cell('overlap_correct_side')} ({r['mean_score_correct_side']:.2f}) | "
                     f"{cell('overlap_wrong_side')} ({r['mean_score_wrong_side']:.2f}) |")
    table = "\n".join(lines)

    with open(os.path.join(out_dir, "transcript_analysis.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(table + "\n")
    with open(os.path.join(out_dir, "transcript_analysis.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(results, f, indent=2)
    print(table)


if __name__ == "__main__":
    main()
