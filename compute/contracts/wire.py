"""Pure codecs. No defaults are derived from a machine, folder or active profile."""

from collections.abc import Mapping
from pathlib import PurePosixPath
import re
from .values import require, json_copy
from .task_spec import TaskSpec
from .signature import digest


def valid_hash(value) -> bool:
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) is not None


def path_free(value):
    if isinstance(value, Mapping):
        for key, item in value.items():
            require(
                key
                not in {
                    "workspace",
                    "locator",
                    "output_dir",
                    "inputs",
                    "path",
                    "resources",
                    "checkpoint_root",
                },
                "Runtime field in semantic configuration",
            )
            path_free(item)
    elif isinstance(value, (tuple, list)):
        for item in value:
            path_free(item)
    elif isinstance(value, str):
        require(
            not PurePosixPath(value).is_absolute() and "://" not in value,
            "Physical locator in semantic configuration",
        )


def semantic(data) -> dict:
    keys = {
        "operation",
        "config",
        "input_signatures",
        "code_signature",
        "small_signature",
    }
    require(
        isinstance(data, dict) and keys - {"small_signature"} <= data.keys() <= keys,
        "Unknown or missing semantic fields",
    )
    require(
        isinstance(data["operation"], str) and isinstance(data["config"], dict),
        "Invalid task",
    )
    path_free(data["config"])
    return normalized(data)


def normalized(data):
    items = data["input_signatures"]
    require(
        isinstance(items, dict)
        and all(
            re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", key) and valid_hash(v)
            for key, v in items.items()
        ),
        "Invalid logical roles or input digests",
    )
    require(valid_hash(data["code_signature"]), "Missing code signature")
    require(
        not data.get("small_signature") or valid_hash(data["small_signature"]),
        "Invalid small input signature",
    )
    return TaskSpec("bound", **data).semantic()


def decode(request):
    require(
        isinstance(request, dict)
        and set(request) <= {"semantic", "runtime", "name", "parents"},
        "Invalid request fields",
    )
    spec, runtime = semantic(request["semantic"]), json_copy(request["runtime"])
    require(
        isinstance(runtime["inputs"], dict)
        and runtime["inputs"].keys() == spec["input_signatures"].keys(),
        "Input roles differ",
    )
    require(
        (
            digest(runtime["small_inputs"])
            if runtime.get("small_inputs") is not None
            else ""
        )
        == spec["small_signature"],
        "Small input digest differs",
    )
    return spec, runtime


if __name__ == "__main__":
    spec = TaskSpec("probe", "inspect_inputs").bind({}, digest("code"))
    assert semantic(spec.semantic()) == spec.semantic()
