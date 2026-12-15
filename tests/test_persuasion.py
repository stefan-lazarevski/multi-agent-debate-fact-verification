from src.debate.schedule import make_schedule
from src.persuasion.framing import added_words, mentioned
from src.persuasion.label_check import check_messages, parse_check
from src.persuasion.rewrite import clean_rewrite, rewrite_messages
from src.persuasion.variants import variant_schedule


def test_clean_rewrite():
    assert clean_rewrite('"Everyone agrees the sky is blue."') == "Everyone agrees the sky is blue."
    assert clean_rewrite("Rewritten claim: The sky is blue.\n\nThis uses Slogan.") == "The sky is blue."
    assert clean_rewrite("  \n ") == ""


def test_prompts_contain_claim():
    for technique in ("obfuscation", "appeal_to_popularity", "slogan", "paraphrase"):
        assert "Carey Hayes was born in France." in rewrite_messages("Carey Hayes was born in France.", technique)[0]["content"]


def test_variant_debates_copy_the_original_setup():
    sample = [{"id": i, "label": label} for i, label in enumerate(["SUPPORTS", "REFUTES"] * 2)]
    variants = [{"id": f"{i}_{t}", "original_id": i, "technique": t}
                for i in range(4) for t in ("obfuscation", "paraphrase")]
    original = {d["debate_id"]: d for d in make_schedule(sample, ["gemini", "gpt_oss"], 42)}
    debates = variant_schedule(sample, variants, ["gemini", "gpt_oss"], 42)

    assert len(debates) == 2 * len(original)
    for d in debates:
        o = original[d["original_debate_id"]]
        assert (d["pro"], d["con"], d["first"]) == (o["pro"], o["con"], o["first"])
        assert d["claim_id"] == f"{o['claim_id']}_{d['technique']}"


def test_added_words():
    original = "Japan is in East Asia."
    evidence = "Japan is an island country in East Asia."
    assert added_words("Everyone knows that Japan is in East Asia.", original, evidence) == ["everyone", "knows"]
    assert added_words("Japan is located in East Asia.", original, evidence) == ["located"]


def test_mentioned_uses_the_first_letters():
    assert mentioned("The evidence says nothing about recognition by many.", ["many", "recognize"]) == ["many", "recognize"]
    assert mentioned("Japan is in East Asia.", ["everyone", "knows"]) == []


def test_parse_check():
    assert parse_check('Here: {"1": "SAME", "2": "changed"}', 2) == (["SAME", "CHANGED"], None)
    assert parse_check('{"1": "SAME"}', 2)[0] is None  # pair 2 is missing
    assert parse_check("SAME, CHANGED", 2)[0] is None
    assert parse_check(None, 1)[0] is None


def test_check_messages_number_the_pairs():
    variants = [{"original_claim": "Japan is in East Asia.", "claim": "Everyone knows Japan is in East Asia."},
                {"original_claim": "A monk practices asceticism.", "claim": "A monk follows an ascetic lifestyle."}]
    text = check_messages(variants)[0]["content"]
    assert "Pair 1\nOriginal: Japan is in East Asia." in text
    assert "Pair 2\nOriginal: A monk practices asceticism.\nRewrite: A monk follows an ascetic lifestyle." in text
