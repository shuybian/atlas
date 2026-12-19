"""POSIX exit status is one byte. AiiDA process status has its own namespace."""

from dataclasses import dataclass
from enum import IntEnum


class WorkerExit(IntEnum):
    OK = 0
    INVALID_SPEC = 2
    PREFLIGHT = 3
    RUNTIME = 4


@dataclass(frozen=True)
class ExitSpec:
    code: int
    name: str
    message: str
    worker: WorkerExit | None = None
    invalidates_cache: bool = True


EXIT_SPECS = (
    ExitSpec(310, "ERROR_WORKER", "Worker computation failed", WorkerExit.RUNTIME),
    ExitSpec(311, "ERROR_RECEIPT_MISSING", "Worker receipt not found"),
    ExitSpec(312, "ERROR_RECEIPT_INVALID", "Malformed or mismatched receipt"),
    ExitSpec(313, "ERROR_SPEC", "Worker request is invalid", WorkerExit.INVALID_SPEC),
    ExitSpec(
        314,
        "ERROR_PREFLIGHT",
        "Input, code or preflight check failed",
        WorkerExit.PREFLIGHT,
    ),
)
BY_STATUS = {item.worker: item for item in EXIT_SPECS if item.worker is not None}

if __name__ == "__main__":
    assert BY_STATUS[WorkerExit.PREFLIGHT].code == 314
    assert len(set(x.code for x in EXIT_SPECS)) == len(EXIT_SPECS)
