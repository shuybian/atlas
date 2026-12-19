import numpy as np
from atlas.contracts.values import require


def threshold(dist, xen, percent):
    require(0 < percent < 100, "Expected a percentile between 0 and 100")
    cutoff = float(np.percentile(dist[xen], percent))
    return (cutoff, dist[xen] < cutoff)


def select(dist, xen, percentile):
    cutoff, passed = threshold(dist, xen, percentile)
    keep = np.ones(len(dist), dtype=bool)
    keep[xen] = passed
    return (cutoff, keep)
