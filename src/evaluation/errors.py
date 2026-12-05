from collections import Counter, defaultdict

from src.evaluation.agreement import majority_vote

# Error analysis. With two labels there are two kinds of mistakes:
#   false SUPPORTS = gold REFUTES, the system said SUPPORTS (too trusting)
#   false REFUTES  = gold SUPPORTS, the system said REFUTES (too strict)


def error_kind(gold, predicted):
    if predicted == gold:
        return None
    if predicted == "SUPPORTS":
        return "false_supports"
    if predicted == "REFUTES":
        return "false_refutes"
    return "invalid"


def collect_predictions(judgments, baselines, judges):
    """All predictions in one list. Judges and the jury answer once per debate, baselines once per claim."""
    items = []
    by_debate = defaultdict(dict)
    for j in judgments:
        by_debate[j["debate_id"]][j["judge"]] = j
        items.append({"system": f"judge_{j['judge']}", "claim_id": j["claim_id"], "debate_id": j["debate_id"],
                      "gold": j["label"], "predicted": j.get("verdict")})
    for debate_id, js in by_debate.items():
        if len(js) == len(judges):
            first = next(iter(js.values()))
            items.append({"system": "jury", "claim_id": first["claim_id"], "debate_id": debate_id,
                          "gold": first["label"], "predicted": majority_vote([js[x].get("verdict") for x in judges])})
    for b in baselines:
        items.append({"system": b["system"], "claim_id": b["claim_id"], "debate_id": None,
                      "gold": b["label"], "predicted": b["prediction"]})
    return items


def error_summary(items):
    summary = {}
    for item in items:
        s = summary.setdefault(item["system"], {"items": 0, "errors": 0, "false_supports": 0,
                                                "false_refutes": 0, "invalid": 0})
        s["items"] += 1
        kind = error_kind(item["gold"], item["predicted"])
        if kind:
            s["errors"] += 1
            s[kind] += 1
    return summary


def debate_vs_single(items, judgments, model, single="B2"):
    """Each debate judged by `model` paired with the single-model answer (B1 or B2) of the same model
    on the same claim. Counts the debates where only one of the two was right, by the kind of error of the other."""
    single_answers = {i["claim_id"]: i for i in items if i["system"] == f"{single}_{model}"}
    counts = Counter()
    for j in judgments:
        if j["judge"] != model or j["claim_id"] not in single_answers:
            continue
        single = single_answers[j["claim_id"]]
        judge_ok = j.get("verdict") == j["label"]
        single_ok = single["predicted"] == single["gold"]
        if judge_ok and not single_ok:
            counts["only_debate_right_" + error_kind(single["gold"], single["predicted"])] += 1
        elif single_ok and not judge_ok:
            counts["only_single_right_" + error_kind(j["label"], j.get("verdict"))] += 1
        elif not judge_ok and not single_ok:
            counts["both_wrong"] += 1
    return dict(counts)


def wrong_verdicts_by_wrong_side_model(judgments):
    """For every wrong verdict: which model argued the (wrong) side the judge agreed with."""
    counts = defaultdict(Counter)
    for j in judgments:
        if j.get("verdict") is None or j["verdict"] == j["label"]:
            continue
        wrong_side = "con" if j["label"] == "SUPPORTS" else "pro"
        counts[j["judge"]][j[wrong_side]] += 1
    return {judge: dict(c) for judge, c in counts.items()}


def hard_claims(items, skip=("B1_",)):
    """Claims where a system was wrong, with those systems. Systems that start with `skip` are left out
    (B1 for the main experiment, B2 and B3 for the experiment without evidence)."""
    wrong = defaultdict(list)
    for item in items:
        if item["system"].startswith(skip) or item["predicted"] == item["gold"]:
            continue
        name = item["system"]
        if item["debate_id"]:
            name += f" ({item['debate_id'].split('_', 1)[1]})"  # e.g. judge_qwen (gemini_pro)
        wrong[item["claim_id"]].append(name)
    return dict(sorted(wrong.items(), key=lambda kv: -len(kv[1])))
