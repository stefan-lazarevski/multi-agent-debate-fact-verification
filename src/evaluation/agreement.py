from collections import Counter
from itertools import combinations

from sklearn.metrics import cohen_kappa_score


def fleiss_kappa(ratings):
    """Fleiss' kappa for several raters.

    ratings: one list per item with the category every rater gave, e.g.
    [["SUPPORTS", "SUPPORTS", "REFUTES"], ...]. Every item needs the same number of raters.

    kappa = (P - Pe) / (1 - Pe), where P is how often two raters agree on the same item
    and Pe is how often they would agree by chance (from how often each category is used).
    """
    n_items = len(ratings)
    n_raters = len(ratings[0])
    category_counts = Counter()
    p_items = []
    for item in ratings:
        counts = Counter(item)
        category_counts.update(counts)
        agreeing_pairs = sum(c * (c - 1) for c in counts.values())
        p_items.append(agreeing_pairs / (n_raters * (n_raters - 1)))

    p_mean = sum(p_items) / n_items
    p_expected = sum((c / (n_items * n_raters)) ** 2 for c in category_counts.values())
    if p_expected == 1:
        return float("nan")  # everybody always used the same category, kappa is not defined
    return (p_mean - p_expected) / (1 - p_expected)


def pairwise_cohen(ratings_by_rater):
    """Cohen's kappa for every pair of raters. ratings_by_rater = {rater: [labels...]}."""
    result = {}
    for a, b in combinations(ratings_by_rater, 2):
        result[f"{a} vs {b}"] = cohen_kappa_score(ratings_by_rater[a], ratings_by_rater[b])
    return result


def majority_vote(votes):
    """Most common vote; None if there is a tie (only possible if some judge failed)."""
    counts = Counter(v for v in votes if v is not None).most_common()
    if not counts or (len(counts) > 1 and counts[0][1] == counts[1][1]):
        return None
    return counts[0][0]
