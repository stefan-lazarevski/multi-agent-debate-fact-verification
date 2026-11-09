import json
import random

# One line of shared_task_dev.jsonl looks like this:
# {"id": 137334, "label": "SUPPORTS", "claim": "Fox 2000 Pictures released the film Soul Food.",
#  "evidence": [[[289914, 283015, "Soul_Food_-LRB-film-RRB-", 0]], ...]}
#
# "evidence" is a list of evidence sets. Every set is enough to verify the claim and
# contains [annotation_id, evidence_id, wikipedia page, sentence number] items.


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def get_evidence_sets(claim):
    sets = []
    for evidence_set in claim["evidence"]:
        pairs = [(page, int(sent)) for _, _, page, sent in evidence_set if page is not None]
        if pairs:
            sets.append(pairs)
    return sets


def get_evidence_sentences(claim):
    """All different (page, sentence number) pairs from all evidence sets, in order."""
    result = []
    for evidence_set in get_evidence_sets(claim):
        for pair in evidence_set:
            if pair not in result:
                result.append(pair)
    return result


def shuffle_balanced(claims, labels, seed):
    """Shuffle the claims of each label separately and then alternate them (S, R, S, R, ...).

    Because of this the first 10, 100 or 200 claims are always balanced, and the
    smaller samples are part of the bigger ones (pilot is inside the main run).
    """
    rng = random.Random(seed)
    groups = []
    for label in labels:
        group = [c for c in claims if c["label"] == label]
        group.sort(key=lambda c: c["id"])  # so the result doesn't depend on the order in the file
        rng.shuffle(group)
        groups.append(group)

    result = []
    for items in zip(*groups):
        result.extend(items)
    return result
