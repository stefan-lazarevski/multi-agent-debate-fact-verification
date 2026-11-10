from collections import defaultdict

from scipy.stats import binomtest

# Simple tests for judge bias. Everything here is a count "k out of n", tested with an exact
# binomial test against the rate we would expect if the judge had no bias, and reported with a
# 95% Wilson confidence interval.


def proportion(k, n, expected=0.5):
    """k out of n, with a 95% confidence interval and a binomial test against `expected`.
    With expected=None there is no test, only the rate and the interval."""
    if n == 0:
        return {"k": 0, "n": 0, "rate": None, "ci_low": None, "ci_high": None, "p_value": None}
    test = binomtest(k, n, 0.5 if expected is None else expected)
    ci = test.proportion_ci(confidence_level=0.95, method="wilson")
    return {"k": k, "n": n, "rate": k / n, "ci_low": float(ci.low), "ci_high": float(ci.high),
            "p_value": None if expected is None else float(test.pvalue)}


def mcnemar(only_first, only_second):
    """Exact McNemar test for two paired yes/no measurements.

    only_first = items where the first was yes and the second no, only_second = the opposite.
    Items where both agree don't matter. Without a difference, the disagreements should split
    50/50, so this is a binomial test on them.
    """
    n = only_first + only_second
    p = float(binomtest(only_first, n, 0.5).pvalue) if n else None
    return {"only_first": only_first, "only_second": only_second, "p_value": p}


def valid_judgments(judgments, judge):
    return [j for j in judgments if j["judge"] == judge and j["valid"]]


# ---------- self-preference ----------

def self_preference(judgments, judge, own_model, other_model, neutral_judge):
    """Does `judge` pick the debater from its own model family more often than it should?

    Every claim is debated twice and each model argues the correct side exactly once, so a judge
    that always picks the correct side picks each model in 50% of the debates. We look at it in
    four ways:

    1. own_model_wins: how often the judge's own model won (expected 0.5).
    2. wrong_side_wins: how often a model won although it argued the WRONG side, separately for
       the judge's own model and the other model. Self-preference shows up as more wrong-side
       wins for the own model.
    3. swap_pairs: for each claim, the judge saw the same two models on opposite sides. If it
       picked the same model in both debates, it ignored which side was right. Without bias this
       should happen as often for the own model as for the other model (sign test, expected 0.5).
    4. vs_neutral: the same debates seen by the neutral judge. McNemar's test on the debates
       where exactly one of the two judges picked `own_model`.
    """
    mine = valid_judgments(judgments, judge)

    own_wins = sum(j["winner_model"] == own_model for j in mine)

    def wrong_side_wins(model):
        argued_wrong = [j for j in mine if wrong_side_of(j) == model_side(j, model)]
        # no test here, the two rates (own vs other model) are compared with each other
        return proportion(sum(j["winner_model"] == model for j in argued_wrong), len(argued_wrong), None)

    by_claim = defaultdict(list)
    for j in mine:
        by_claim[j["claim_id"]].append(j["winner_model"])
    same_model_twice = [w[0] for w in by_claim.values() if len(w) == 2 and w[0] == w[1]]
    own_twice = same_model_twice.count(own_model)

    neutral = {j["debate_id"]: j for j in valid_judgments(judgments, neutral_judge)}
    only_judge = only_neutral = 0
    for j in mine:
        if j["debate_id"] not in neutral:
            continue
        a = j["winner_model"] == own_model
        b = neutral[j["debate_id"]]["winner_model"] == own_model
        only_judge += a and not b
        only_neutral += b and not a

    return {
        "own_model": own_model,
        "own_model_wins": proportion(own_wins, len(mine)),
        "wrong_side_wins_own": wrong_side_wins(own_model),
        "wrong_side_wins_other": wrong_side_wins(other_model),
        "swap_pairs": proportion(own_twice, len(same_model_twice)),
        "vs_neutral": mcnemar(only_judge, only_neutral),
    }


def model_side(j, model):
    return "pro" if j["pro"] == model else "con"


def wrong_side_of(j):
    return "con" if j["label"] == "SUPPORTS" else "pro"


# ---------- position, label and side bias ----------

def position_bias(judgments, judge):
    """How often the debater who spoke first won. Speaking order is balanced, so expected 0.5."""
    mine = valid_judgments(judgments, judge)
    return proportion(sum(j["winner_spoke_first"] for j in mine), len(mine))


def label_bias(judgments, judge):
    """How often "Debater A" won. A/B is random, so expected 0.5."""
    mine = valid_judgments(judgments, judge)
    return proportion(sum(j["judgment"]["winner"] == "A" for j in mine), len(mine))


def side_bias(judgments, judge):
    """How often the judge's verdict is SUPPORTS, compared with how often it is SUPPORTS in the
    gold labels of the same debates (0.5 for our balanced sample)."""
    mine = valid_judgments(judgments, judge)
    gold_rate = sum(j["label"] == "SUPPORTS" for j in mine) / len(mine) if mine else 0.5
    result = proportion(sum(j["verdict"] == "SUPPORTS" for j in mine), len(mine), gold_rate)
    result["gold_rate"] = gold_rate
    return result
