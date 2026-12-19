import numpy as np
from atlas.contracts.values import require
from atlas.domain.schema import cells as C

"Validate names before conversion, sort gene sets once, preserve sample order."


def names(index, axis):
    require(not index.hasnans, f"Missing {axis} names")
    labels = index.astype(str)
    require(labels.is_unique and (not (labels == "").any()), f"Invalid {axis} names")
    return labels


def spaces(xenium, reference, minimum):
    panel = sorted(set.intersection(*xenium))
    shared = sorted(set(panel) & reference)
    require(len(shared) >= max(1, minimum), f"Only {len(shared)} shared genes")
    return (panel, shared)


def coordinates(coords, n):
    if coords is None:
        return np.full((n, C.NDIM), np.nan)
    require(coords.shape == (n, C.NDIM), f"Expected {C.NDIM} spatial coordinates")
    return coords


def inputs(rows, ref):
    require(
        rows and len({r["sample"] for r in rows}) == len(rows),
        "Duplicate or absent section IDs",
    )
    require(
        len({r["path"] for r in rows} | {str(ref)}) == len(rows) + 1,
        "Duplicate input file",
    )
    return [{"sample": C.REF, "patient": "", "path": str(ref)}, *rows]


def section(x, obs, genes):
    require(x.shape == (len(obs), len(genes)), "obs, var and X disagree")
