"""JSON receipt schema, shared by both sides of the process boundary."""

import json
from pathlib import PurePosixPath
from .wire import valid_hash
from .values import require, encoded
from .exit_codes import WorkerExit


def descriptor(item):
    name = PurePosixPath(item["path"])
    require(
        not name.is_absolute()
        and ".." not in name.parts
        and name.parts
        and "\\" not in str(name),
        "Unsafe output path",
    )
    require(
        type(item["byte_size"]) is int and item["byte_size"] >= 0, "Invalid byte size"
    )
    require(
        valid_hash(item["signature"])
        and isinstance(item["artifact_kind"], str)
        and item["artifact_kind"],
        "Invalid descriptor",
    )
    require(isinstance(item["summary"], dict), "Invalid output summary")


def parse(text: str) -> dict:
    data = json.loads(text)
    require(
        data["version"] == 1 and type(data["exit_code"]) is int,
        "Unknown receipt schema",
    )
    code = WorkerExit(data["exit_code"])
    require(data["status"] == code.name, "Receipt status differs from exit code")
    return checked(data, code)


def checked(data, code):
    require(
        all(
            isinstance(data[k], dict)
            for k in ("input_signatures", "outputs", "metrics", "diagnostics")
        ),
        "Malformed receipt",
    )
    if code == WorkerExit.OK:
        require(
            "product" in data["outputs"] and valid_hash(data["task_signature"]),
            "Incomplete result",
        )
        require(
            valid_hash(data["code_signature"])
            and all(valid_hash(v) for v in data["input_signatures"].values()),
            "Bad signatures",
        )
        for item in data["outputs"].values():
            descriptor(item)
    else:
        require(not data["outputs"], "Failed tasks cannot publish outputs")
    encoded(data)
    return data


if __name__ == "__main__":
    assert (
        parse(
            '{"version":1,"status":"INVALID_SPEC","exit_code":2,"metrics":{},"outputs":{},"input_signatures":{},"diagnostics":{}}'
        )["exit_code"]
        == 2
    )
