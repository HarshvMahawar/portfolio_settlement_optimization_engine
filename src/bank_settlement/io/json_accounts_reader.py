import json
from typing import Dict


def load_accounts(path: str) -> Dict[str, str]:
    """
    Loading accounts from json
    """
    with open(path, "r") as f:
        return json.load(f)
