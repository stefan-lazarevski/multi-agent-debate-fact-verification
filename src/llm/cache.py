import hashlib
import json
import os


def make_key(provider, model_id, messages, params):
    # hash of everything that changes the answer of the model
    text = json.dumps([provider, model_id, messages, params], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Cache:
    """Saves every API response in a jsonl file so we never send the same request twice.

    If a run crashes or hits the rate limit we can just start it again and
    everything that was already done is read from here.
    """

    def __init__(self, path):
        self.path = path
        self.data = {}
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    try:
                        record = json.loads(line)
                    except json.JSONDecodeError:
                        continue  # last line can be broken if the script was killed while writing
                    self.data[record["key"]] = record

    def get(self, key):
        return self.data.get(key)

    def add(self, record):
        self.data[record["key"]] = record
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
