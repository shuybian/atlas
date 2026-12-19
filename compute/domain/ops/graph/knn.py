import numpy as np
from sklearn import config_context
from sklearn.neighbors import NearestNeighbors
from threadpoolctl import threadpool_limits
from atlas.contracts.values import require
from atlas.domain.schema import cells as C
from atlas.domain.preflight.knn import sizing
from atlas.domain.preflight.knn import budget

"Cross-technology exact search. This is separate from the Scanpy graph."


def populations(tech):
    ref, xen = (np.flatnonzero(tech == C.REF), np.flatnonzero(tech == C.XEN))
    require(len(ref) + len(xen) == len(tech), "Unknown technology")
    return (ref, xen)


def exact(z, ref, xen, options, size):
    nn = NearestNeighbors(
        n_neighbors=options["k"], algorithm="brute", metric="euclidean", n_jobs=1
    )
    with (
        config_context(working_memory=options["memory_mib"]),
        threadpool_limits(limits=options["threads"]),
    ):
        nn.fit(z[ref])
        for start in range(0, len(xen), size):
            query = xen[start : start + size]
            yield (query, nn.kneighbors(z[query]))


def vote(codes, idx):
    hits = codes[idx]
    totals = np.column_stack([(hits == i).sum(1) for i in range(int(hits.max()) + 1)])
    return totals.argmax(1)


def measure(z, ref, xen, options, truth=None):
    plan = sizing(len(ref), len(xen), z.shape[1], options)
    budget(plan, options)
    batches = exact(z, ref, xen, options, plan["batch_rows"])
    return (collect(len(z), batches, truth), plan)


def collect(n, batches, truth):
    distances = np.zeros(n, dtype="float32")
    winners = None if truth is None else np.full(n, -1, dtype=np.int32)
    for query, (d, idx) in batches:
        distances[query] = d.mean(1)
        if truth is not None:
            winners[query] = vote(truth, idx)
    require(np.isfinite(distances).all(), "Nonfinite neighbor distances")
    return (distances, winners)


if __name__ == "__main__":
    z = np.array([[0.0, 0.0], [3.0, 4.0], [0.0, 1.0]])
    batches = exact(
        z, np.array([0, 1]), np.array([2]), dict(k=1, memory_mib=8, threads=1), 1
    )
    distances, votes = collect(3, batches, np.array([2, 3]))
    assert distances[2] == 1 and votes[2] == 2
