import json

from utils.config import ROOT


def load_json(file_name):
    """Read a test-data file from the data/ folder."""
    with open(ROOT / "data" / file_name, encoding="utf-8") as f:
        return json.load(f)
