from atlas.contracts.values import require

"A conservative distance tile estimate, not an RSS limit."


def sizing(n_ref, n_query, dims, opt):
    require(
        0 < opt["k"] <= n_ref and n_query > 0,
        "Need K references and at least one Xenium cell",
    )
    width = 16 * (n_ref + dims + opt["k"])
    batch = min(int(opt["memory_mib"] * 2**20) // width, opt["query_rows"], n_query)
    require(
        batch >= 1 and opt["threads"] > 0,
        "Insufficient distance tile budget or invalid threads",
    )
    return dict(
        reference=n_ref,
        queries=n_query,
        pairs=n_query * n_ref,
        batch_rows=batch,
        batches=(n_query + batch - 1) // batch,
        tile_bytes=batch * width,
        reference_float32_bytes=n_ref * dims * 4,
    )


def budget(plan, options):
    cap = options.get("max_pairs")
    require(
        cap is None or plan["pairs"] <= cap,
        f"Exact kNN requires {plan['pairs']:,} comparisons, exceeding max_pairs={cap}. Inspect atlas knn before adjusting.",
    )
