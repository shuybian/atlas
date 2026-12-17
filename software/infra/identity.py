from __future__ import annotations

import hashlib
import json


def compute_run_id(task: str, input_digests: dict, params: dict, code_digest: str) -> str:
    payload = {
        "task": task,
        "inputs": dict(sorted(input_digests.items())),
        "params": params,
        "code": code_digest,
    }
    digest = hashlib.sha256(
        json.dumps(payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:12]
    return f"{task}__{digest}"
