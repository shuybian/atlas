from __future__ import annotations


def run(inputs: dict, params: dict | None = None) -> dict:
    threshold = int(params["threshold"])
    passed = []
    rejected = []

    for raw in inputs["values"]:
        if not raw:
            continue
        val = int(raw)
        if val >= threshold:
            passed.append(val)
        else:
            rejected.append(val)

    return {"passed": passed, "rejected": rejected}