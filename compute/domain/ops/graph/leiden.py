import anndata as ad
import scanpy as sc
from atlas.domain.preflight import leiden


def partition(matrix, resolution, options):
    leiden.validate(options)
    scratch = ad.AnnData(shape=(matrix.shape[0], 0))
    sc.tl.leiden(
        scratch,
        adjacency=matrix,
        resolution=resolution,
        flavor=leiden.BACKEND,
        directed=False,
        random_state=options["seed"],
        n_iterations=options["n_iterations"],
        use_weights=options["use_weights"],
    )
    return scratch.obs["leiden"].to_numpy(dtype="int32")
