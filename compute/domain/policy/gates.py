"""Classify evidence. An ordinary review stop is a value, never an exception."""

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class GateVerdict:
    status: Literal["PASS", "FAIL", "NEED_REVIEW"]
    reasons: tuple[str, ...] = ()

    def to_dict(self) -> dict:
        return dict(status=self.status, reasons=list(self.reasons))


def failures(diagnostics: dict, policy: dict) -> list[str]:
    reasons = list(diagnostics.get("errors", []))
    if diagnostics.get("status", "OK") not in (
        "OK",
        "PASS",
        "SUCCEEDED",
        "NEED_REVIEW",
    ):
        reasons.append("upstream failure")
    if "min_cells" in policy and diagnostics.get("cells", 0) < policy["min_cells"]:
        reasons.append("below min_cells")
    return reasons


def evaluate_gate(diagnostics: dict, config: dict) -> GateVerdict:
    policy = config.get("gate", config)
    errors = failures(diagnostics, policy)
    if errors:
        return GateVerdict("FAIL", tuple(errors))
    if (
        diagnostics.get("need_review")
        or policy.get("require_review")
        or diagnostics.get("status") == "NEED_REVIEW"
    ):
        return GateVerdict(
            "NEED_REVIEW", (diagnostics.get("reason", "manual review required"),)
        )
    return GateVerdict("PASS", ("all checks passed",))


if __name__ == "__main__":
    assert evaluate_gate({"cells": 8}, {"min_cells": 10}).status == "FAIL"
    assert evaluate_gate({"cells": 12}, {"min_cells": 10}).status == "PASS"
    assert evaluate_gate({}, {"require_review": True}).status == "NEED_REVIEW"
