import numpy as np
from atlas.contracts.values import require

"Equal settings and input adjacency identify a repeatable clustering trial."
DEFAULTS = dict(seed=0, n_iterations=2, use_weights=True)
BACKEND = "igraph"


def validate(options):
    require(options.keys() == DEFAULTS.keys(), "Unknown Leiden option")
    require(
        type(options["seed"]) is int and 0 <= options["seed"] < 2**32,
        "Invalid Leiden seed",
    )
    n = options["n_iterations"]
    require(
        type(n) is int and (n == -1 or n > 0),
        "Leiden n_iterations must be -1 or positive",
    )
    require(type(options["use_weights"]) is bool, "use_weights must be boolean")


def settings(config, name):
    values = {**DEFAULTS, **config}
    overrides = values.pop("overrides", {})
    options = {**values, **overrides.get(name, {})}
    validate(options)
    return options


def adjacency(matrix, n, resolution):
    require(
        matrix.shape == (n, n) and matrix.nnz > 0, "Missing or misaligned adjacency"
    )
    require(
        np.isfinite(matrix.data).all() and (matrix.data >= 0).all(),
        "Invalid graph weights",
    )
    require(np.isfinite(resolution) and resolution > 0, "Expected positive resolution")
