import numpy as np
import pandas as pd
from atlas.domain.schema import cells as C
from atlas.contracts.values import require
from atlas.domain.ops.table.filtering import threshold


def teach(truth, xen, dist, votes, percent):
    cutoff, near = threshold(dist, xen, percent)
    chosen = xen[near]
    classes = np.unique(truth[votes < 0])
    require(
        np.all((votes[xen] >= 0) & (votes[xen] < len(classes))), "Invalid teacher votes"
    )
    return (labels(truth, xen, chosen, classes, votes), cutoff, len(chosen))


def labels(truth, xen, chosen, classes, winners):
    lab = truth.astype(object, copy=True)
    lab[xen] = C.UNKNOWN
    lab[chosen] = classes[winners[chosen]]
    return pd.Categorical(lab)
