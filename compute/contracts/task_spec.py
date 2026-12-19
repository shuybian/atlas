"""A plan references logical parents. Only a bound semantic spec participates in caching."""

from dataclasses import dataclass, field, replace
from collections.abc import Mapping
from .values import freeze, plain, json_copy, require


@dataclass(frozen=True)
class RuntimeBindings:
    inputs: Mapping[str, str]
    output_dir: str
    resources: Mapping = field(default_factory=dict)
    checkpoint_root: str | None = None
    small_inputs: dict | None = None

    def to_dict(self) -> dict:
        return json_copy(vars(self))


@dataclass(frozen=True)
class TaskSpec:
    name: str
    operation: str
    parents: Mapping[str, str] = field(default_factory=dict)
    config: Mapping = field(default_factory=dict)
    input_signatures: Mapping[str, str] = field(default_factory=dict)
    code_signature: str = ""
    small_signature: str = ""

    def __post_init__(self):
        for key in ("parents", "config", "input_signatures"):
            require(isinstance(getattr(self, key), Mapping), key + " must be a mapping")
            object.__setattr__(self, key, freeze(json_copy(getattr(self, key))))

    def semantic(self) -> dict:
        return dict(
            operation=self.operation,
            config=plain(self.config),
            input_signatures=plain(self.input_signatures),
            code_signature=self.code_signature,
            small_signature=self.small_signature,
        )

    def to_dict(self) -> dict:
        return dict(
            name=self.name, parents=plain(self.parents), semantic=self.semantic()
        )

    def bind(
        self, signatures: Mapping[str, str], code: str, small: str = ""
    ) -> "TaskSpec":
        return replace(
            self,
            input_signatures=signatures,
            code_signature=code,
            small_signature=small,
        )


if __name__ == "__main__":
    job = TaskSpec("06", "leiden", {"graph": "05.graph"}, {"resolution": 0.5})
    assert job.bind({"graph": "hash"}, "code").semantic()["config"] == {
        "resolution": 0.5
    }
    assert "name" not in job.semantic()
