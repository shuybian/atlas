import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from atlas.domain.schema import cells as C
from atlas.domain.schema import tables as T
from atlas.contracts.values import require


def partial(x, cols, labels, xen, n):
    matrix = x[:, cols].toarray().astype("float64")
    total = np.maximum(1, np.asarray(x.sum(axis=1), dtype="float64"))
    membership = csr_matrix(
        (np.ones(len(labels)), (labels, np.arange(len(labels)))), shape=(n, len(labels))
    )
    return np.stack(
        [
            membership @ np.log1p(matrix * 10000.0 / total),
            membership @ (matrix > 0),
            membership @ (np.log1p(matrix) * xen[:, None]),
        ]
    )


def aggregate(data, cols, labels, block):
    n = int(labels.max()) + 1
    totals = np.zeros((3, n, len(cols)))
    xen = (data.obs[C.TECH] == C.XEN).to_numpy()
    for i in range(0, len(labels), block):
        s = slice(i, i + block)
        totals += partial(data.X[s], cols, labels[s], xen[s], n)
    return means(totals, np.bincount(labels), np.bincount(labels[xen], minlength=n))


def means(totals, counts, xcounts):
    require((counts > 0).all(), "Expected contiguous Leiden groups")
    totals[:2] /= counts[None, :, None]
    totals[2] /= np.where(xcounts > 0, xcounts, np.nan)[:, None]
    return totals


def frames(panels, genes, matrices):
    result = {}
    for name, matrix in zip(T.PANEL_STATS, matrices, strict=True):
        tab = pd.DataFrame(matrix, columns=genes).rename_axis(C.GROUP)
        for key, panel in panels.items():
            present = [g for g in panel if g in tab.columns]
            if present:
                result[f"{key}_{name}.csv"] = tab[present].reset_index()
    return result
