from __future__ import annotations

import json
from pathlib import Path

LEDGER = Path("metadata/registry.jsonl")


def record(event: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, sort_keys=True, ensure_ascii=False) + "\n")


def load_all() -> list[dict]:
    if not LEDGER.exists():
        return []
    return [
        json.loads(line)
        for line in LEDGER.read_text(encoding="utf-8").splitlines()
        if line
    ]