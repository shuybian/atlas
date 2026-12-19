import numpy as np
import pandas as pd
from atlas.domain.schema import cells as C

"Biological transformations on already checked input blocks."
LEVEL1 = {"iTAL": "TAL", "iPT": "PT", "DCT_CNT_PC": "DCT_CNT_CD"}


def reference(obs):
    labels = obs[C.SOURCE].astype(str).replace(LEVEL1)
    return obs.assign(
        **{C.TECH: C.REF, C.PATIENT: obs[C.SAMPLE], C.TRUTH: labels}
    ).drop(columns=C.SOURCE)


def xenium(spec, names, total):
    fields = {
        C.SAMPLE: spec["sample"],
        C.PATIENT: spec["patient"],
        C.TECH: C.XEN,
        C.PROJECT: "Xenium_Susztak",
        C.TRUTH: C.UNKNOWN,
        C.SECONDARY: C.UNKNOWN,
        C.PRED: C.UNKNOWN,
        C.TOTAL: total,
        C.MT: np.float32(0),
    }
    return pd.DataFrame(fields, index=names)


def normalize_obs(frame):
    obs = frame.astype(
        {**dict.fromkeys(C.CATEGORIES, "category"), C.TOTAL: "float32", C.MT: "float32"}
    )
    obs.index = pd.Index(
        obs[C.SAMPLE].astype(str).to_numpy() + "_" + obs.index.astype(str).to_numpy()
    )
    return obs


def filter_panel(x, panel_cols, threshold):
    full = np.asarray(x.sum(axis=1, dtype="float64")).ravel()
    counts = np.asarray(x[:, panel_cols].sum(axis=1, dtype="float64")).ravel()
    return (full, counts >= threshold)
