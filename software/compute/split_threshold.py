from __future__ import annotations

from pathlib import Path

from software.hw_sw.breakpoint.read_bp import read_bp
from software.hw_sw.breakpoint.write_bp import write_bp


def run(inputs: dict[str, Path], outputs: dict[str, Path], params: dict | None = None) -> None:
    threshold = int((params or {})["threshold"])
    passed, rejected = [], []
    for raw in read_bp(inputs["values"]):
        if not raw:
            continue
        val = int(raw)
        (passed if val >= threshold else rejected).append(val)
    write_bp(outputs["passed"], passed)
    write_bp(outputs["rejected"], rejected)