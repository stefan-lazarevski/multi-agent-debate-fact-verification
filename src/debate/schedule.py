import random


def make_schedule(sample, debaters, seed):
    """Makes the list of debates we have to run.

    Every claim is debated twice: once with debaters[0] as PRO and debaters[1] as CON,
    and once the other way around. This way we can tell if a judge likes a model or a side.

    Who speaks first is random but balanced: we take the claims of each label in pairs,
    and for each side assignment one claim of the pair gets PRO first and the other CON first.
    So in every even-sized prefix of the sample (10, 100, 200 claims) PRO and CON speak first
    equally often, for both side assignments and both labels.

    Each pair gets its own random generator (seeded with the seed and the claim id), so the
    pilot debates stay exactly the same when we later run 100 or 200 claims.
    """
    a, b = debaters
    assignments = [(a, b), (b, a)]  # (pro, con)

    # who speaks first, for every (claim id, assignment)
    first = {}
    for label in sorted(set(ex["label"] for ex in sample)):
        ids = [ex["id"] for ex in sample if ex["label"] == label]  # already in sample order
        for i in range(0, len(ids), 2):
            pair = ids[i:i + 2]
            rng = random.Random(f"{seed}_{pair[0]}")
            for assignment in assignments:
                order = ["pro", "con"]
                rng.shuffle(order)
                for claim_id, side in zip(pair, order):
                    first[(claim_id, assignment)] = side

    debates = []
    for ex in sample:
        for pro, con in assignments:
            debates.append({
                "debate_id": f"{ex['id']}_{pro}_pro",
                "claim_id": ex["id"],
                "pro": pro,
                "con": con,
                "first": first[(ex["id"], (pro, con))],
            })
    return debates
