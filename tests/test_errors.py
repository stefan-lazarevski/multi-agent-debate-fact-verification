from src.evaluation.errors import (collect_predictions, debate_vs_single, error_kind, error_summary, hard_claims,
                                   wrong_verdicts_by_wrong_side_model)


def judgment(judge, claim_id, label, verdict, pro="gemini", con="gpt_oss"):
    return {"judge": judge, "claim_id": claim_id, "debate_id": f"{claim_id}_{pro}_pro", "label": label,
            "verdict": verdict, "pro": pro, "con": con}


def test_error_kind():
    assert error_kind("SUPPORTS", "SUPPORTS") is None
    assert error_kind("REFUTES", "SUPPORTS") == "false_supports"
    assert error_kind("SUPPORTS", "REFUTES") == "false_refutes"
    assert error_kind("SUPPORTS", None) == "invalid"


def test_summary_jury_and_comparison_with_b2():
    judges = ["gemini", "qwen", "gpt_oss"]
    judgments = [judgment("gemini", 1, "SUPPORTS", "REFUTES"), judgment("qwen", 1, "SUPPORTS", "REFUTES"),
                 judgment("gpt_oss", 1, "SUPPORTS", "SUPPORTS"),
                 judgment("gemini", 2, "REFUTES", "REFUTES"), judgment("qwen", 2, "REFUTES", "REFUTES"),
                 judgment("gpt_oss", 2, "REFUTES", "REFUTES")]
    baselines = [{"system": "B2_gemini", "claim_id": 1, "label": "SUPPORTS", "prediction": "SUPPORTS"},
                 {"system": "B2_gemini", "claim_id": 2, "label": "REFUTES", "prediction": "SUPPORTS"}]
    items = collect_predictions(judgments, baselines, judges)
    s = error_summary(items)
    assert s["judge_gemini"] == {"items": 2, "errors": 1, "false_supports": 0, "false_refutes": 1, "invalid": 0}
    assert s["jury"]["false_refutes"] == 1  # 2 of 3 judges said REFUTES on claim 1
    assert s["B2_gemini"]["false_supports"] == 1

    c = debate_vs_single(items, judgments, "gemini")
    assert c == {"only_single_right_false_refutes": 1, "only_debate_right_false_supports": 1}

    # on claim 1 the wrong side (REFUTES = con) was argued by gpt_oss
    assert wrong_verdicts_by_wrong_side_model(judgments) == {"gemini": {"gpt_oss": 1}, "qwen": {"gpt_oss": 1}}
    hard = hard_claims(items)
    assert set(hard) == {1, 2} and len(hard[1]) == 3  # gemini, qwen and the jury


def test_comparison_with_b1_and_hard_claims_without_evidence():
    judgments = [judgment("gemini", 1, "SUPPORTS", "SUPPORTS")]
    baselines = [{"system": "B1_gemini", "claim_id": 1, "label": "SUPPORTS", "prediction": "REFUTES"},
                 {"system": "B2_gemini", "claim_id": 1, "label": "SUPPORTS", "prediction": "REFUTES"}]
    items = collect_predictions(judgments, baselines, ["gemini"])
    assert debate_vs_single(items, judgments, "gemini", "B1") == {"only_debate_right_false_refutes": 1}
    assert hard_claims(items, skip=("B2_", "B3_")) == {1: ["B1_gemini"]}
