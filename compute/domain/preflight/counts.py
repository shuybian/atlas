import numpy as np
from atlas.contracts.values import require
from atlas.domain.schema import cells as C

"Validate numeric blocks while streaming. All input checks run before fitting."


def validate_counts(x):
    values = x.data
    require(
        np.isfinite(values).all()
        and (values >= 0).all()
        and np.equal(values, np.floor(values)).all(),
        "Expected finite nonnegative integer X",
    )
    require((values <= 2**24).all(), "Counts must be exactly representable in float32")
    require(x.has_canonical_format, "Invalid CSR block after sorting")
    return x


def canonical(block):
    x = block.tocsr(copy=True)
    require((x.data >= 0).all(), "Negative raw count")
    x.sum_duplicates()
    x.eliminate_zeros()
    return validate_counts(x)


def reference(obs):
    require(not obs[list(C.NATIVE)].isna().any().any(), "Missing snRNA covariate")
    require(
        ~obs[C.SOURCE].astype(str).isin([C.UNKNOWN, ""]).any(),
        "Missing reference truth",
    )


def combined(obs, size, coords):
    require(
        obs.index.is_unique and len(obs) == size, "Duplicate or misaligned cell IDs"
    )
    require(np.isfinite(obs[[C.TOTAL, C.MT]].values).all(), "Nonfinite covariate")
    require(coords.shape == (len(obs), C.NDIM), "Spatial rows out of sync")
    require(set(obs[C.TECH]) == {C.REF, C.XEN}, "No surviving Xenium or no reference")
