"""Checks if all models from config.yaml work with our API keys.

python -m scripts.check_models

The free model lists change often, so we run this before every experiment.
"""

from src.config import load_config
from src.llm import LLMClient

config = load_config()
client = LLMClient(config)
messages = [{"role": "user", "content": "Reply with exactly one word: OK"}]

for name, model in config["models"].items():
    print(f"\n{name}: {model['model_id']} ({model['provider']})")

    try:
        available = [m.replace("models/", "") for m in client.list_models(model["provider"])]
        if model["model_id"] in available:
            print("  model id found")
        else:
            # print similar names, e.g. to find the newest gemini flash-lite id
            first_word = model["model_id"].split("/")[-1].split("-")[0]
            print("  model id NOT found, similar:", [m for m in available if first_word in m])
    except Exception as e:
        print("  could not get model list:", e)

    try:
        r = client.chat(name, messages, temperature=0, max_tokens=256, use_cache=False, tag="check_models")
        print(f"  answer: {r['text'].strip()!r}, tokens: {r['usage'].get('total_tokens')}, {r['latency']}s")
    except Exception as e:
        print("  request FAILED:", e)
