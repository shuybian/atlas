import numpy as np
import pandas as pd
from atlas.domain.schema import cells as C
from atlas.domain.preflight.rows import same

"Model diagnostics consume aligned values only."


def agreement(obs, predicted, ids):
    same(ids, predicted[C.ROW].to_numpy())
    ref = (obs[C.TECH] == C.REF).to_numpy()
    truth = obs[C.TRUTH].to_numpy()[ref]
    correct = predicted[C.PRED].to_numpy()[ref] == truth
    return (
        pd.DataFrame(dict(truth=truth, correct=correct))
        .groupby("truth")
        .correct.agg(["size", "mean"])
        .reset_index()
    )


def deviation(z):
    from sklearn.preprocessing import StandardScaler

    stats = StandardScaler()
    for start in range(0, len(z), 65536):
        stats.partial_fit(z[start : start + 65536])
    return np.sqrt(stats.var_)
