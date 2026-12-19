import pandas as pd
from atlas.domain.ops.stats.group import sizes
from atlas.domain.ops.stats.group import sample
from atlas.domain.schema import cells as C
from atlas.domain.schema import tables as T


def vote(obs, key):
    table = pd.crosstab(obs[C.GROUP], obs[key].astype(str))
    return pd.DataFrame(
        {key + "_vote": table.idxmax(1), key + "_purity": table.max(1) / table.sum(1)}
    )


def summary(obs, medians):
    table = sizes(obs[C.GROUP], obs[C.TECH])
    for key in (C.PRED, C.TRUTH):
        table = table.join(vote(obs, key))
    return table.join(medians)


def evidence(obs, cap, seed):
    xen = obs.loc[obs[C.TECH] == C.XEN, [C.GROUP, *C.QC]]
    medians = xen.groupby(C.GROUP)[list(C.QC)].median()
    selected = sample(xen[C.GROUP].to_numpy(), cap, seed) if len(xen) else []
    return {
        T.MEDIANS: medians.reset_index(),
        T.SUMMARY: summary(obs, medians).reset_index(),
        T.VIOLINS: xen.iloc[selected],
    }
