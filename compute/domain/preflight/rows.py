import numpy as np
from atlas.contracts.values import require

"Stable atlas ordinals. Never silently sort one half of a row-aligned pair."


def checked_rows(rows, size=None):
    require(
        rows.ndim == 1 and rows.dtype.kind in "iu" and (len(rows) > 0),
        "Missing or invalid row IDs",
    )
    require(
        rows[0] >= 0 and np.all(rows[1:] > rows[:-1]),
        "Row IDs must be ordered and unique",
    )
    if size is not None:
        require(rows[-1] < size, "Row ID out of bounds")
    return rows


def align(parent, child):
    checked_rows(parent)
    checked_rows(child)
    slots = np.searchsorted(parent, child)
    require(
        np.all(slots < len(parent)) and np.array_equal(parent[slots], child),
        "Row lineage mismatch",
    )
    return slots


def same(parent, child):
    require(
        np.array_equal(parent, child), "Expected identical row membership and order"
    )


def partition(rows, labels):
    require(
        labels.shape == rows.shape and labels.dtype.kind in "iu", "Invalid partition"
    )
    require(labels.min() >= 0 and labels.max() < len(rows), "Invalid cluster ID")
    require(np.all(np.bincount(labels) > 0), "Expected contiguous Leiden groups")
    return labels
