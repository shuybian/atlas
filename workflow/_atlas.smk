import hashlib
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path.cwd().resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from software.infra.identity import compute_run_id
from software.infra.io.fingerprint import fingerprint
from software.infra.layout import run_dir_for
from software.infra.registry import record

TASK = config["task"]
IN = config["inputs"]
PARAMS = config.get("params", {})


def _code_digest(workflow_dir: Path) -> str:
    candidates = set()
    atlas_smk = (PROJECT_ROOT / "workflow" / "_atlas.smk").resolve()
    if atlas_smk.is_file():
        candidates.add(atlas_smk)
    for root in (PROJECT_ROOT / "software", workflow_dir.resolve()):
        for p in root.rglob("*"):
            if (
                p.is_file()
                and "__pycache__" not in p.parts
                and (p.suffix in (".py", ".smk") or p.name == "Snakefile")
            ):
                candidates.add(p.resolve())
    code_map = {
        p.relative_to(PROJECT_ROOT).as_posix(): fingerprint(p)
        for p in sorted(candidates)
    }
    return "code-v1:" + hashlib.sha256(
        json.dumps(code_map, sort_keys=True).encode("utf-8")
    ).hexdigest()


INPUT_FPS = {k: fingerprint(p) for k, p in sorted(IN.items())}
CODE_FP = _code_digest(Path(workflow.basedir))

RUN_ID = compute_run_id(TASK, INPUT_FPS, PARAMS, CODE_FP)
OUT = str(run_dir_for(RUN_ID))
config["run_id"] = RUN_ID


onsuccess:
    record({
        "kind": "run",
        "run_id": RUN_ID,
        "task": TASK,
        "inputs": INPUT_FPS,
        "code": CODE_FP,
        "params": PARAMS,
        "status": "ok",
    })

onerror:
    record({
        "kind": "run",
        "run_id": RUN_ID,
        "task": TASK,
        "inputs": INPUT_FPS,
        "code": CODE_FP,
        "params": PARAMS,
        "status": "failed",
    })