import numpy as np
import pandas as pd
from atlas.domain.schema import cells as C
from atlas.contracts.values import require


def sample(labels, cap, seed):
    require(cap > 0, "Expected a positive sample cap")
    rng = np.random.default_rng(seed)
    groups = (
        pd.Series(labels).groupby(np.asarray(labels).astype(str), sort=True).indices
    )
    return np.sort(
        np.concatenate(
            [rng.choice(g, min(cap, len(g)), replace=False) for g in groups.values()]
        )
    )


def sizes(labels, tech):
    frame = pd.DataFrame({C.GROUP: labels, "xen": np.asarray(tech) == C.XEN})
    counts = frame.groupby(C.GROUP).xen.agg(n_total="size", n_xenium="sum")
    return counts.assign(n_snrna=counts.n_total - counts.n_xenium)
