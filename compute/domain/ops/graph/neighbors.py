import anndata as ad
import scanpy as sc
from atlas.contracts.values import require


def neighbors(z, options, key):
    require(len(z) > options["neighbors"] >= 2, "Fewer cells than graph neighbors")
    data = ad.AnnData(shape=(len(z), 0), obsm={key: z})
    sc.pp.neighbors(
        data,
        use_rep=key,
        n_neighbors=options["neighbors"],
        random_state=options["seed"],
    )
    return data
