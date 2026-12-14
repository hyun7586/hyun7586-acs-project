"""Load config.yaml (values) and .env (secrets)."""
import os
from pathlib import Path

import yaml


def load(path="config.yaml"):
    cfg = yaml.safe_load(Path(path).read_text())
    cfg["_root"] = Path(path).resolve().parent
    return cfg


def env(name, dotenv=".env"):
    """Secret from the environment, else from .env. Never printed."""
    if name in os.environ:
        return os.environ[name]
    p = Path(dotenv)
    if p.exists():
        for line in p.read_text().splitlines():
            k, _, v = line.partition("=")
            if k.strip() == name:
                return v.strip().strip('"')
    return ""
