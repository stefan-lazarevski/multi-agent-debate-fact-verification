import hashlib
import os

from src.config import project_path
from src.data.fever import load_jsonl
from src.debate.schedule import make_schedule

VARIANTS_PATH = "data/processed/persuasion_variants.jsonl"
SHEET_PATH = "data/annotations/persuasion_annotator{}.csv"  # manual label check, one sheet per student


def load_variants(n, techniques=None):
    """The variants of the first n claims of the sample (empty rewrites are left out)."""
    path = project_path(VARIANTS_PATH)
    if not os.path.exists(path):
        raise FileNotFoundError(f"{VARIANTS_PATH} is missing, run scripts.make_variants first")
    first_ids = {ex["id"] for ex in load_jsonl(project_path("data/processed/fever_dev_sample.jsonl"))[:n]}
    return [v for v in load_jsonl(path)
            if v["original_id"] in first_ids and v["claim"] and (techniques is None or v["technique"] in techniques)]


def item_code(variant_id):
    # the annotation sheets use a short code instead of the variant id, because the id shows the technique
    return hashlib.sha1(variant_id.encode()).hexdigest()[:8]


def variant_schedule(sample, variants, debaters, seed):
    """A debated variant gets exactly the same setup as the debate of its original claim in
    experiment 1: same sides, same first speaker and (in the judge) the same A/B labels.
    So the only difference between the two debates is the wording of the claim."""
    by_original = {}
    for v in variants:
        by_original.setdefault(v["original_id"], []).append(v)

    debates = []
    for d in make_schedule(sample, debaters, seed):
        for v in by_original.get(d["claim_id"], []):
            debates.append({
                **d,
                "debate_id": f"{d['debate_id']}_{v['technique']}",
                "claim_id": v["id"],
                "original_debate_id": d["debate_id"],
                "technique": v["technique"],
            })
    return debates
