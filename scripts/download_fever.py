"""Downloads the FEVER dev set and the wikipedia dump (~1.7 GB) into data/raw/.

python -m scripts.download_fever
"""

import os

import requests
from tqdm import tqdm

from src.config import load_config, project_path


def download(url, path):
    if os.path.exists(path):
        print(f"{path} already exists, skipping")
        return
    tmp_path = path + ".part"  # so a broken download doesn't look finished
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        size = int(r.headers.get("content-length", 0))
        with open(tmp_path, "wb") as f, tqdm(total=size, unit="B", unit_scale=True, desc=os.path.basename(path)) as bar:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                f.write(chunk)
                bar.update(len(chunk))
    os.replace(tmp_path, path)


def main():
    cfg = load_config()["data"]
    raw_dir = project_path(cfg["raw_dir"])
    os.makedirs(raw_dir, exist_ok=True)
    download(cfg["fever_dev_url"], os.path.join(raw_dir, "shared_task_dev.jsonl"))
    download(cfg["wiki_pages_url"], os.path.join(raw_dir, "wiki-pages.zip"))


if __name__ == "__main__":
    main()
