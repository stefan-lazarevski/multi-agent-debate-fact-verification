import itertools

from src.evaluation.bias import label_bias, mcnemar, position_bias, proportion, self_preference, side_bias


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


def test_proportion_and_mcnemar():
    r = proportion(7, 10)
    assert round(r["p_value"], 4) == 0.3438 and r["ci_low"] < 0.7 < r["ci_high"]
    assert proportion(0, 0)["rate"] is None
    assert mcnemar(0, 0)["p_value"] is None
    assert mcnemar(10, 0)["p_value"] < 0.01
