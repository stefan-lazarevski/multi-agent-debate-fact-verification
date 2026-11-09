import os

import yaml
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_config(path=None):
    # also loads the API keys from .env into environment variables
    load_dotenv(os.path.join(ROOT, ".env"))
    with open(path or os.path.join(ROOT, "config.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def project_path(path):
    # paths in config.yaml are relative to the project folder
    if os.path.isabs(path):
        return path
    return os.path.join(ROOT, path)
