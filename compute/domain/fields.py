"""Structural field names for matrices, arrays and logical tables. No biology, colors or filenames."""


class Cells:
    X, OBS, VAR, OBSM, OBSP, UNS = ("X", "obs", "var", "obsm", "obsp", "uns")
    SPATIAL, NDIM = ("spatial", 2)
    FIELDS = (OBS, VAR, OBSM, OBSP, UNS)

    TECH, PROJECT, SAMPLE, PATIENT = ("tech", "proj", "orig_ident", "patient_id")
    REF, XEN, UNKNOWN = ("snRNA", "Xenium", "Unknown")

    SOURCE, TRUTH, SECONDARY = (
        "annotation",
        "annotation_final_level1",
        "annotation_final_level1B",
    )
    TEACHER, PRED, SCORE = ("annotation_teacher", "C_scANVI", "C_scANVI_score")
    TOTAL, NG, MT, KNN = ("nCount_RNA", "n_genes", "percent_mt", "knn_dist_scvi")
    GROUP = "group"
    QC = (TOTAL, NG, MT, KNN)
    NATIVE = (SAMPLE, SOURCE, PROJECT, SECONDARY, PRED, TOTAL, MT)
    CATEGORIES = (SAMPLE, PATIENT, TECH, PROJECT, TRUTH, SECONDARY, PRED)

    ROW, INDEX, REFERENCE_TRUTH = ("row", "atlas_row", "annotation_ref_truth")
    RAW, CLEAN, MERGED = (
        "annotation_postscanvi_level2",
        "annotation_clean_level2",
        "annotation_clean_level2b",
    )
    COMPARTMENT, CONFIDENCE, EXCLUDE = (
        "compartment_postscanvi",
        "annotation_confidence",
        "qc_exclude",
    )


class Keys:
    ROWS, LATENT, DISTANCE, XEN, KEEP, VOTES = (
        "rows",
        "latent",
        "distance",
        "xen",
        "keep",
        "votes",
    )
    VI, ANVI = ("X_scVI", "X_scANVI")
    COARSE = "leiden_coarse"
    NEIGHBORS, CONNECTIVITIES, DISTANCES = ("neighbors", "connectivities", "distances")
    UMAP, DEFAULT_MAP = ("umap", "X_umap")
    PREVIEW_MD = 0.5

    @staticmethod
    def layout(md: float) -> str:
        return f"{Keys.DEFAULT_MAP}_md{md}"

    @staticmethod
    def global_partition(res: float) -> str:
        return f"leiden_postscanvi_{res}"

    @staticmethod
    def local_partition(res: float) -> str:
        return f"sub_{res}"


class Tables:
    # 逻辑表名（无 .csv 后缀）
    PANEL_STATS = ("mean", "fraction", "xenium_log")
    MEDIANS, SUMMARY, VIOLINS = ("qc_by_cluster", "summary", "violins")
    DEG, TOP = ("wilcoxon", "top_deg")
    TEACHER, PREDICTIONS, AGREEMENT = ("teacher", "predictions", "snrna_agreement")
    ANNOTATIONS, HISTORY = ("annotations", "history")
    MAPPING, CROSS, COUNTS = ("level2b_map", "level2_vs_level2b_counts", "counts_by_tech")

    # 注释输入表列名
    CLUSTER, LABEL, CLEAN, COMPARTMENT, CONFIDENCE, EXCLUDE = (
        "cl",
        "level2_label",
        "clean_label",
        "compartment",
        "confidence",
        "qc_exclude",
    )
    LABEL_COLUMNS = (LABEL, CLEAN, COMPARTMENT, CONFIDENCE)


if __name__ == "__main__":
    assert Keys.layout(0.5) == "X_umap_md0.5"
    assert not Tables.SUMMARY.endswith(".csv")