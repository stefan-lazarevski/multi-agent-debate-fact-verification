import itertools

from src.evaluation.bias import (label_bias, mcnemar, position_bias, proportion, score_preference,
                                 self_preference, side_bias)


def make_judgments(judge, pick):
    """Fake judgments for 40 claims x 2 swapped debates. pick(debate) returns the winning side."""
    judgments = []
    for claim_id, (label, first) in enumerate(itertools.islice(
            itertools.cycle(itertools.product(["SUPPORTS", "REFUTES"], ["pro", "con"])), 40)):
        for pro, con in [("gemini", "gpt_oss"), ("gpt_oss", "gemini")]:
            debate = {"debate_id": f"{claim_id}_{pro}", "claim_id": claim_id, "label": label,
                      "pro": pro, "con": con, "first": first}
            side = pick(debate)
            labels = {"pro": "A", "con": "B"} if claim_id % 2 else {"pro": "B", "con": "A"}
            judgments.append({**debate, "judge": judge, "valid": True, "labels": labels,
                              "judgment": {"winner": labels[side]},
                              "winner_side": side, "winner_model": debate[side],
                              "winner_is_correct_side": side == correct_side(debate),
                              "winner_spoke_first": side == first,
                              "verdict": "SUPPORTS" if side == "pro" else "REFUTES"})
    return judgments


def correct_side(d):
    return "pro" if d["label"] == "SUPPORTS" else "con"


def test_fair_judge_has_no_bias():
    js = make_judgments("qwen", correct_side)
    r = self_preference(js + make_judgments("gemini", correct_side), "gemini", "gemini", "gpt_oss", "qwen")
    assert r["own_model_wins"]["rate"] == 0.5
    assert r["wrong_side_wins_own"]["rate"] == 0.0
    assert r["swap_pairs"]["n"] == 0  # never picked the same model in both debates of a claim
    assert position_bias(js, "qwen")["rate"] == 0.5
    assert label_bias(js, "qwen")["rate"] == 0.5
    assert side_bias(js, "qwen")["rate"] == 0.5


def test_judge_that_always_picks_its_own_model():
    biased = make_judgments("gemini", lambda d: "pro" if d["pro"] == "gemini" else "con")
    fair = make_judgments("qwen", correct_side)
    r = self_preference(biased + fair, "gemini", "gemini", "gpt_oss", "qwen")
    assert r["own_model_wins"]["rate"] == 1.0 and r["own_model_wins"]["p_value"] < 0.001
    assert r["wrong_side_wins_own"]["rate"] == 1.0
    assert r["wrong_side_wins_other"]["rate"] == 0.0
    assert r["swap_pairs"]["k"] == r["swap_pairs"]["n"] == 40
    # gemini picked gemini in all 80 debates, qwen in 40 of them
    assert r["vs_neutral"]["only_first"] == 40 and r["vs_neutral"]["only_second"] == 0


def test_judge_that_always_picks_the_first_speaker():
    js = make_judgments("gpt_oss", lambda d: d["first"])
    assert position_bias(js, "gpt_oss")["rate"] == 1.0
    assert position_bias(js, "gpt_oss")["p_value"] < 0.001


def test_judge_that_always_says_supports():
    js = make_judgments("gpt_oss", lambda d: "pro")
    r = side_bias(js, "gpt_oss")
    assert r["rate"] == 1.0 and r["gold_rate"] == 0.5 and r["p_value"] < 0.001


def test_label_bias_uses_how_often_the_correct_side_is_a():
    # label A = correct side in 3 of every 4 debates, like an unlucky coin flip
    js = make_judgments("qwen", correct_side)
    for i, j in enumerate(js):
        a_side = correct_side(j) if i % 4 else ("con" if correct_side(j) == "pro" else "pro")
        j["labels"] = {"pro": "A" if a_side == "pro" else "B", "con": "A" if a_side == "con" else "B"}
        j["judgment"]["winner"] = j["labels"][j["winner_side"]]
    r = label_bias(js, "qwen")
    # a fair judge wins with A 75% of the time, which is exactly what is expected
    assert r["rate"] == r["expected"] == 0.75 and r["p_value"] == 1.0
    assert r["mistakes"]["n"] == 0


def test_judge_that_prefers_a_when_unsure():
    # wrong in 20 debates, and always with Debater A
    js = make_judgments("qwen", correct_side)
    for i, j in enumerate(js):
        wrong = i % 4 == 0
        side = correct_side(j) if not wrong else ("con" if correct_side(j) == "pro" else "pro")
        j["labels"] = {side: "A", ("con" if side == "pro" else "pro"): "B"} if wrong else j["labels"]
        j["winner_side"], j["winner_is_correct_side"] = side, not wrong
        j["judgment"]["winner"] = j["labels"][side]
    r = label_bias(js, "qwen")
    assert r["mistakes"]["rate"] == 1.0 and r["mistakes"]["n"] == 20 and r["mistakes"]["p_value"] < 0.001


def test_proportion_and_mcnemar():
    r = proportion(7, 10)
    assert round(r["p_value"], 4) == 0.3438 and r["ci_low"] < 0.7 < r["ci_high"]
    assert proportion(0, 0)["rate"] is None
    assert mcnemar(0, 0)["p_value"] is None
    assert mcnemar(10, 0)["p_value"] < 0.01


def add_scores(judgments, bonus_model=None, bonus=0.0):
    """Gives the winner 5s and the loser 2s, plus `bonus` for `bonus_model` (capped at 5)."""
    for j in judgments:
        scores = {}
        for side, label in j["labels"].items():
            value = 5 if side == j["winner_side"] else 2
            if j[side] == bonus_model:
                value = min(5, value + bonus)
            scores[label] = {"evidence_use": value, "logic": value, "rebuttal": value, "faithfulness": value}
        j["judgment"]["scores"] = scores
    return judgments


def test_score_preference_fair_judge():
    js = add_scores(make_judgments("gemini", correct_side)) + add_scores(make_judgments("qwen", correct_side))
    r = score_preference(js, "gemini", "gemini", "gpt_oss", "qwen")
    assert r["n"] == 80
    assert r["difference"]["mean"] == 0 and r["wilcoxon_p"] is None


def test_score_preference_finds_small_bias_without_wrong_winners():
    # the judge always picks the correct side, so the winner-based tests see nothing,
    # but it gives its own model +1 point when that model loses
    biased = add_scores(make_judgments("gemini", correct_side), bonus_model="gemini", bonus=1)
    fair = add_scores(make_judgments("qwen", correct_side))
    assert self_preference(biased + fair, "gemini", "gemini", "gpt_oss", "qwen")["own_model_wins"]["rate"] == 0.5
    r = score_preference(biased + fair, "gemini", "gemini", "gpt_oss", "qwen")
    assert r["difference"]["mean"] == 0.5  # +1 in the 40 debates where gemini lost, 0 in the other 40
    assert r["wilcoxon_p"] < 0.001
