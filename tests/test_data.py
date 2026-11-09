import json
import zipfile

from scripts.prepare_data import select_sample
from src.data.fever import get_evidence_sentences, shuffle_balanced
from src.data.wiki import extract_pages, parse_lines, read_page_id


def make_claim(id, label, evidence=None):
    return {"id": id, "label": label, "claim": f"claim {id}", "evidence": evidence or []}


def test_evidence_sentences_without_duplicates():
    claim = make_claim(1, "SUPPORTS", [
        [[1, 1, "Page_A", 0], [1, 2, "Page_B", 3]],
        [[2, 3, "Page_A", 0]],
    ])
    assert get_evidence_sentences(claim) == [("Page_A", 0), ("Page_B", 3)]


def test_shuffle_balanced():
    claims = [make_claim(i, "SUPPORTS" if i % 3 else "REFUTES") for i in range(300)]
    labels = ["SUPPORTS", "REFUTES"]
    order = shuffle_balanced(claims, labels, seed=42)

    assert [c["label"] for c in order[:4]] == ["SUPPORTS", "REFUTES", "SUPPORTS", "REFUTES"]
    assert len(order) == 200  # only 100 REFUTES claims, so 100 of each
    # same seed gives the same order even if the input order is different
    assert order == shuffle_balanced(list(reversed(claims)), labels, seed=42)


def test_select_sample_skips_missing_evidence():
    candidates = [
        make_claim(1, "SUPPORTS", [[[0, 0, "P1", 0]]]),
        make_claim(2, "REFUTES", [[[0, 0, "Missing", 0]]]),
        make_claim(3, "SUPPORTS", [[[0, 0, "P1", 1]]]),
        make_claim(4, "REFUTES", [[[0, 0, "P2", 0]]]),
    ]
    pages = {"P1": {0: "A -LRB- b -RRB- .", 1: "C ."}, "P2": {0: "D ."}}
    sample, skipped = select_sample(candidates, pages, ["SUPPORTS", "REFUTES"], 2)

    assert skipped == [2]
    assert [e["id"] for e in sample] == [1, 4]
    assert sample[0]["evidence"][0]["text"] == "A (b)."


def test_wiki_parsing():
    assert parse_lines("0\tFirst .\tLink1\tLink2\n1\t\n2\tThird .") == {0: "First .", 1: "", 2: "Third ."}
    assert read_page_id('{"id": "Soul_Food", "text": "", "lines": ""}') == "Soul_Food"
    assert read_page_id('{"id": "Caf\\u00e9", "text": "", "lines": ""}') == "Café"


def test_extract_pages(tmp_path):
    pages = [
        {"id": "Page_A", "text": "", "lines": "0\tAlpha .\n1\tBeta ."},
        {"id": "Unused", "text": "", "lines": "0\tNo ."},
    ]
    zip_path = tmp_path / "wiki-pages.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.writestr("wiki-pages/wiki-001.jsonl", "\n".join(json.dumps(p) for p in pages))
        zf.writestr("__MACOSX/wiki-pages/._wiki-001.jsonl", b"\xb0\x00 not text")

    assert extract_pages(zip_path, {"Page_A"}) == {"Page_A": {0: "Alpha .", 1: "Beta ."}}
