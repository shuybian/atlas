# software/infra/layout.py
from __future__ import annotations

from pathlib import Path

RUNS_ROOT = Path("runs")


def run_dir_for(run_id: str) -> Path:
    return RUNS_ROOT / run_id