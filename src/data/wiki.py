import json
import zipfile

from tqdm import tqdm

# wiki-pages.zip has 109 jsonl files with ~5.4M pages. One page looks like:
# {"id": "Page_Title", "text": "...", "lines": "0\tFirst sentence .\tlink\n1\tSecond sentence ."}
# We go through the zip once and keep only the pages we need, so we don't have to unzip it.


def parse_lines(lines):
    """Turns the "lines" field into {sentence number: sentence}."""
    sentences = {}
    for row in lines.split("\n"):
        parts = row.split("\t")  # number, sentence, links...
        if len(parts) >= 2 and parts[0].isdigit():
            sentences[int(parts[0])] = parts[1]
    return sentences


def read_page_id(line):
    # every line starts with {"id": "...", so we can get the id without parsing
    # the whole json, which is a lot faster for 5.4 million lines
    start = len('{"id": "')
    end = line.find('", "', start)
    if not line.startswith('{"id": "') or end == -1:
        return json.loads(line)["id"]
    return json.loads('"' + line[start:end] + '"')  # json.loads fixes escaped characters like é


def extract_pages(zip_path, page_ids):
    """Returns {page id: {sentence number: sentence}} for the pages in page_ids."""
    page_ids = set(page_ids)
    pages = {}
    with zipfile.ZipFile(zip_path) as zf:
        # the zip also has macOS files (__MACOSX/._wiki-001.jsonl) which we skip
        files = sorted(n for n in zf.namelist() if n.endswith(".jsonl") and "__MACOSX" not in n)
        for name in tqdm(files, desc="reading wiki files"):
            with zf.open(name) as f:
                for line in f:
                    line = line.decode("utf-8")
                    if read_page_id(line) in page_ids:
                        page = json.loads(line)
                        pages[page["id"]] = parse_lines(page["lines"])
            if len(pages) == len(page_ids):
                break
    return pages
