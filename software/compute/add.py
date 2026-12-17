from __future__ import annotations

from pathlib import Path

from software.hw_sw.breakpoint.read_bp import read_bp
from software.hw_sw.breakpoint.write_bp import write_bp


def run(inputs: dict[str, Path], outputs: dict[str, Path], params: dict | None = None) -> None:
    a = int(read_bp(inputs["a"])[0])
    b = int(read_bp(inputs["b"])[0])
    write_bp(outputs["result"], [a + b])