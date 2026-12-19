"""Defensive JSON copies and immutable configuration values."""

from collections.abc import Mapping
from types import MappingProxyType
import json


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def plain(value):
    if isinstance(value, Mapping):
        require(all(isinstance(k, str) for k in value), "JSON keys must be strings")
        return {k: plain(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [plain(v) for v in value]
    return value


def freeze(value):
    if isinstance(value, Mapping):
        return MappingProxyType({k: freeze(v) for k, v in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(freeze(v) for v in value)
    return value


def encoded(value) -> str:
    return json.dumps(
        plain(value),
        allow_nan=False,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def json_copy(value):
    return json.loads(encoded(value))


if __name__ == "__main__":
    assert json_copy(freeze({"r": [1]})) == {"r": [1]}
