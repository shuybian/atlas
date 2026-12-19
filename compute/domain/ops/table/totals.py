"""Summary counts over annotated obs. Vocabulary is injected as data."""

import pandas as pd
from compute.domain.fields import Cells as C, Tables as T


def summaries(obs: pd.DataFrame, vocab: dict) -> dict:
    a, b = obs[C.CLEAN], obs[C.MERGED]
    return {
        T.MAPPING: pd.Series(vocab["level2b_map"], name=C.MERGED)
        .rename_axis(C.CLEAN)
        .reset_index(),
        T.CROSS: pd.crosstab(a, b).reset_index(),
        T.COUNTS: pd.crosstab(b, obs[C.TECH])
        .reindex(vocab["order_clean_b"], fill_value=0)
        .reset_index(),
    }


def metrics(obs: pd.DataFrame) -> dict:
    return dict(
        cells=len(obs),
        level2=int(obs[C.CLEAN].nunique()),
        level2b=int(obs[C.MERGED].nunique()),
        snRNA=int((obs[C.TECH] == C.REF).sum()),
    )