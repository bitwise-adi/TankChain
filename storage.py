import json
import os
from models import Blockchain


def save_blockchain(blockchain: Blockchain, filename: str):
    # Ensure directory exists
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(blockchain.to_dict(), f, indent=2)


def load_blockchain(filename: str):
    if not os.path.exists(filename):
        return None
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return Blockchain.from_dict(data)
    except Exception:
        return None
