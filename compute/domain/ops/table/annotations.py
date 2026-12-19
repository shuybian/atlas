"""Pure obs projections. Vocabulary is passed as data, never imported as code."""

import pandas as pd
from compute.contracts.values import require
from compute.domain.fields import Cells as C, Tables as T


def to_level2b(series, vocab: dict) -> pd.Categorical:
    normalized = pd.Series(series).astype(str).replace(vocab["l2_rename"])
    return pd.Categorical(
        normalized.map(vocab["level2b_map"]),
        categories=vocab["order_clean_b"],
    )


def annotations(table: pd.DataFrame, clusters, vocab: dict) -> dict:
    mapping = table[[*T.LABEL_COLUMNS, T.EXCLUDE]].astype(
        dict.fromkeys(T.LABEL_COLUMNS, "category")
    )
    matches = mapping.loc[clusters.astype(int)]
    exclude = matches[T.EXCLUDE].to_numpy(dtype=bool)
    retained = matches.loc[~exclude, T.CLEAN]
    require(
        retained.isin(vocab["order_clean"]).all(),
        "Retained type outside clean vocabulary",
    )
    return {
        C.RAW: pd.Categorical(matches[T.LABEL], categories=vocab["order"]),
        C.CLEAN: pd.Categorical(matches[T.CLEAN], categories=vocab["order_clean"]),
        C.MERGED: to_level2b(matches[T.CLEAN], vocab),
        C.COMPARTMENT: matches[T.COMPARTMENT].array,
        C.CONFIDENCE: matches[T.CONFIDENCE].array,
        C.EXCLUDE: exclude,
    }


def model_columns(teacher, predictions, distance) -> dict:
    return {
        C.TEACHER: teacher[C.TEACHER].array,
        C.PRED: predictions[C.PRED].array,
        C.SCORE: predictions[C.SCORE].to_numpy("float32"),
        C.KNN: distance,
    }


def assemble(base, rows, model, partitions, review):
    columns = {C.INDEX: rows, C.REFERENCE_TRUTH: base[C.TRUTH].array}
    return base.assign(**columns, **model, **partitions, **review)


if __name__ == "__main__":
    import numpy as np

    vocab = {
        "order": ["PT", "Fibro-1", "Doublet"],
        "order_clean": ["PT", "Fibro-1"],
        "order_clean_b": ["PT", "Fibroblast"],
        "l2_rename": {},
        "level2b_map": {"PT": "PT", "Fibro-1": "Fibroblast"},
    }
    tab = pd.DataFrame(
        {
            T.LABEL: ["Fibro-1", "Doublet"],
            T.CLEAN: ["Fibro-1", "Doublet"],
            T.COMPARTMENT: ["Stroma", "Exclude"],
            T.CONFIDENCE: ["high", "low"],
            T.EXCLUDE: [False, True],
        },
        index=[0, 1],
    )
    out = annotations(tab, np.array([0, 1]), vocab)
    assert list(out[C.MERGED]) == ["Fibroblast", np.nan] or out[C.MERGED][0] == "Fibroblast"
    assert list(out[C.EXCLUDE]) == [False, True]