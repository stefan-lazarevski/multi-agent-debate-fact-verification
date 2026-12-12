import os

import yaml
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_config(path=None):
    # also loads the API keys from .env into environment variables
    load_dotenv(os.path.join(ROOT, ".env"))
    with open(path or os.path.join(ROOT, "config.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def results_dir(n, no_evidence=False, persuasion=False):
    """results/n100 for the main experiment, results/n100_no_evidence for experiment 2
    and results/n100_persuasion for experiment 3."""
    if persuasion:
        return project_path(f"results/n{n}_persuasion")
    return project_path(f"results/n{n}_no_evidence" if no_evidence else f"results/n{n}")


def project_path(path):
    # paths in config.yaml are relative to the project folder
    if os.path.isabs(path):
        return path
    return os.path.join(ROOT, path)
