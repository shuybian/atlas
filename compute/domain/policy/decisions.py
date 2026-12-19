"""A failed gate cannot be approved away. A vote is valid for exactly one basis."""

from dataclasses import dataclass, asdict
from typing import Literal


@dataclass(frozen=True)
class Decision:
    action: Literal["HALT", "NEED_REVIEW", "CONTINUE", "COMPLETE"]
    reason: str

    def to_dict(self) -> dict:
        return asdict(self)


def status(verdict):
    return verdict["status"] if isinstance(verdict, dict) else verdict.status


def approved(review, basis):
    if not review or review.get("approved") is not True:
        return False
    return bool(str(review.get("reviewer") or "").strip()) and (
        not basis or review.get("basis") == basis
    )


def decide_next(diagnostics, verdicts, review_input, config) -> Decision:
    states = {status(item) for item in verdicts}
    if (
        not states
        or not states.issubset({"PASS", "NEED_REVIEW"})
        or (review_input or {}).get("approved") is False
    ):
        return Decision("HALT", "rejected, missing or failed evidence")
    if "NEED_REVIEW" in states and not approved(review_input, diagnostics.get("basis")):
        return Decision("NEED_REVIEW", "missing or stale approval")
    if diagnostics.get("complete") or config.get("terminal", False):
        return Decision("COMPLETE", "segment finished")
    return Decision("CONTINUE", "ready for next segment")


if __name__ == "__main__":
    evidence = {"basis": "b"}
    assert (
        decide_next(evidence, [{"status": "NEED_REVIEW"}], None, {}).action
        == "NEED_REVIEW"
    )
    assert (
        decide_next(evidence, [{"status": "FAIL"}], {"approved": True}, {}).action
        == "HALT"
    )
