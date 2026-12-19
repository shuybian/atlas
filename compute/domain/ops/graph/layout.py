import scanpy as sc
from atlas.domain.schema import keys as K


def coordinates(data, md, seed):
    sc.tl.umap(data, min_dist=md, random_state=seed)
    return data.obsm[K.DEFAULT_MAP]
