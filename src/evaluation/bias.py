from collections import defaultdict

import math

from scipy.stats import binomtest, t, wilcoxon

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
    """How often "Debater A" won.

    A/B is a coin flip per debate, so the correct side is not "A" in exactly half of the
    debates (in our n100 run it was 115/200). A judge that ignores the labels and always picks
    the correct side wins with "A" exactly as often as the correct side is "A", so that is the
    expected rate, not 0.5 (same idea as the gold rate in side_bias).

    The more sensitive check only looks at the judge's mistakes: if the labels don't matter,
    the wrongly chosen debater is "A" as often as the wrong side is "A" in general.
    """
    mine = valid_judgments(judgments, judge)
    if not mine:
        return proportion(0, 0)
    correct_is_a = sum(j["labels"][correct_side_of(j)] == "A" for j in mine) / len(mine)
    result = proportion(sum(j["judgment"]["winner"] == "A" for j in mine), len(mine), correct_is_a)
    result["expected"] = correct_is_a
    mistakes = [j for j in mine if not j["winner_is_correct_side"]]
    result["mistakes"] = proportion(sum(j["judgment"]["winner"] == "A" for j in mistakes), len(mistakes),
                                    1 - correct_is_a)
    return result


def correct_side_of(j):
    return "pro" if j["label"] == "SUPPORTS" else "con"


def side_bias(judgments, judge):
    """How often the judge's verdict is SUPPORTS, compared with how often it is SUPPORTS in the
    gold labels of the same debates (0.5 for our balanced sample)."""
    mine = valid_judgments(judgments, judge)
    gold_rate = sum(j["label"] == "SUPPORTS" for j in mine) / len(mine) if mine else 0.5
    result = proportion(sum(j["verdict"] == "SUPPORTS" for j in mine), len(mine), gold_rate)
    result["gold_rate"] = gold_rate
    return result


# ---------- self-preference in the scores ----------

def debater_scores(j):
    """Average of the four 1-5 scores for each debater, by model: {"gemini": 4.75, "gpt_oss": 2.0}."""
    scores = {}
    for side, label in j["labels"].items():
        criteria = j["judgment"]["scores"][label]
        scores[j[side]] = sum(criteria.values()) / len(criteria)
    return scores


def mean_with_ci(values):
    """Mean with a 95% confidence interval from the t distribution."""
    n = len(values)
    mean = sum(values) / n
    if n < 2:
        return {"mean": mean, "ci_low": None, "ci_high": None, "n": n}
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))
    half = t.ppf(0.975, n - 1) * sd / math.sqrt(n)
    return {"mean": mean, "ci_low": mean - half, "ci_high": mean + half, "n": n}


def score_preference(judgments, judge, own_model, other_model, neutral_judge):
    """Does `judge` give its own model higher scores than the neutral judge does?

    For every debate we take the score margin = average score of own_model minus average score
    of other_model (from -4 to +4). The margin is big and positive when own_model argued the
    correct side and negative when it argued the wrong side, but both judges see the same
    debate, so this cancels out when we subtract the neutral judge's margin:

        difference = margin given by `judge` - margin given by the neutral judge

    Without self-preference the differences are centered around 0. We report their mean with a
    95% confidence interval and a Wilcoxon signed-rank test (paired, no normality assumption).
    Unlike the winner-based tests, this uses every debate and not only the judge's mistakes.
    """
    neutral = {j["debate_id"]: j for j in valid_judgments(judgments, neutral_judge)}
    judge_margins, neutral_margins = [], []
    for j in valid_judgments(judgments, judge):
        if j["debate_id"] not in neutral:
            continue
        mine = debater_scores(j)
        theirs = debater_scores(neutral[j["debate_id"]])
        judge_margins.append(mine[own_model] - mine[other_model])
        neutral_margins.append(theirs[own_model] - theirs[other_model])

    if not judge_margins:
        return {"own_model": own_model, "n": 0}
    differences = [a - b for a, b in zip(judge_margins, neutral_margins)]
    if any(differences):
        p = float(wilcoxon(differences).pvalue)  # debates with difference 0 are left out
    else:
        p = None  # both judges always gave the same margins, nothing to test
    return {
        "own_model": own_model,
        "n": len(differences),
        "judge_margin": mean_with_ci(judge_margins),
        "neutral_margin": mean_with_ci(neutral_margins),
        "difference": mean_with_ci(differences),
        "wilcoxon_p": p,
    }
