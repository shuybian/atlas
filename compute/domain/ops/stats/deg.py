import scanpy as sc
from atlas.domain.schema import cells as C
from atlas.contracts.values import require


def wilcoxon(sub):
    require(
        sub.obs[C.GROUP].nunique() > 1 and sub.obs[C.GROUP].value_counts().min() >= 2,
        "Wilcoxon requires multiple groups with at least two cells per group",
    )
    sc.pp.normalize_total(sub, target_sum=10000.0)
    sc.pp.log1p(sub)
    sc.tl.rank_genes_groups(sub, C.GROUP, method="wilcoxon", pts=True, use_raw=False)
    return sc.get.rank_genes_groups_df(sub, group=None)


def top30(table):
    allowed = table.loc[table.pvals_adj < 0.05]
    ranked = allowed.sort_values([C.GROUP, "scores"], ascending=[True, False])
    return ranked.groupby(C.GROUP, observed=True).head(30)
