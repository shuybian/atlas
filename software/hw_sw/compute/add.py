from __future__ import annotations


def run(inputs: dict, params: dict | None = None) -> dict:
    a = int(inputs["a"][0])
    b = int(inputs["b"][0])
    return {"result": [a + b]}