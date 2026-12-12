"""Persistence diagrams from a distance matrix, plus scrambled data to compare against.

Reading a diagram here: imagine a threshold rising from 0. Two stocks are
linked once their distance is below the threshold.
  H0 bar: a separate group of stocks. It ends ("dies") when the group links to another.
  H1 bar: a ring of stocks, each linked to the next but not across the ring.
          It is born when the ring closes and dies when links across fill it in.
A long bar is a feature that survives over a wide range of thresholds.
"""
import numpy as np
from persim import wasserstein
from ripser import ripser

from .factors import remove_market


def diagrams(distance, maxdim=1):
    """[H0, H1] arrays of (birth, death). The one never-ending H0 bar is dropped."""
    out = ripser(distance, distance_matrix=True, maxdim=maxdim)["dgms"]
    return [d[np.isfinite(d[:, 1])] for d in out]


def lifetimes(diagram):
    return diagram[:, 1] - diagram[:, 0]


def summarize(dgms):
    """A few plain numbers describing one window's diagrams."""
    h0, h1 = dgms[0], dgms[1]
    life = lifetimes(h1)
    return {
        "h0_mean_death": float(h0[:, 1].mean()),        # typical distance to nearest group
        "h0_max_death": float(h0[:, 1].max()),          # the most isolated stock or group
        "h1_count": int(len(life)),                      # number of rings
        "h1_total": float(life.sum()),                   # summed ring lifetimes
        "h1_max": float(life.max()) if len(life) else 0.0,   # longest-lived ring
    }


def diagram_distance(a, b):
    """How much one diagram must be moved to become the other (Wasserstein distance)."""
    if len(a) == 0 and len(b) == 0:
        return 0.0
    return float(wasserstein(a, b))


# ---- scrambled versions of a return window, used as "what would noise give us?" ----

def shuffle_each_stock(history, rng):
    """Every stock keeps its own returns but in a random order: no shared movement at all."""
    return np.column_stack([rng.permutation(column) for column in history.T])


def market_only(history, market, rng):
    """Keep each stock's link to SPY; scramble everything else."""
    residual, alpha, beta = remove_market(history, market)
    fitted = history - residual
    return fitted + shuffle_each_stock(residual, rng)


def market_and_groups(history, market, labels, rng):
    """Keep the link to SPY and to the stock's own group average; scramble the rest.

    If real data shows more structure than this, the structure is finer than
    "market plus sectors".
    """
    residual, alpha, beta = remove_market(history, market)
    kept = np.zeros_like(residual)
    for g in np.unique(labels):
        members = np.flatnonzero(labels == g)
        if len(members) < 2:
            continue
        for i in members:
            others = members[members != i]
            factor = residual[:, others].mean(axis=1)
            factor = factor - factor.mean()
            slope = factor @ residual[:, i] / (factor @ factor)
            kept[:, i] = slope * factor
    leftover = residual - kept
    return (history - residual) + kept + shuffle_each_stock(leftover, rng)


def path_bars(levels):
    """Valley barcode of ONE series (0-dimensional sublevel-set persistence).

    Picture water rising from the bottom of the chart. Every valley (local low)
    starts its own pool at the valley's level: its birth. When the water reaches
    the peak between two pools they join, and the pool with the higher floor
    ends there: its death. The deepest pool never ends and is left out.

    Returns a list of (birth, death, position of the valley), one per pool that
    ends. death - birth is the size of a dip that was fully recovered inside the
    window. Call with the negated series to get the same for peaks.
    """
    x = [float(v) for v in levels]
    n = len(x)
    root, floor, bars = [-1] * n, [0] * n, []      # floor = position of a pool's lowest point
    for i in sorted(range(n), key=x.__getitem__):
        root[i], floor[i] = i, i
        for j in (i - 1, i + 1):
            if 0 <= j < n and root[j] >= 0:
                a, b = i, j
                while root[a] != a:
                    a = root[a]
                while root[b] != b:
                    b = root[b]
                if a == b:
                    continue
                young, old = (a, b) if x[floor[a]] >= x[floor[b]] else (b, a)
                if x[i] > x[floor[young]]:
                    bars.append((x[floor[young]], x[i], floor[young]))
                root[young] = old
    return bars


def path_pairs(levels):
    """Same sweep as path_bars, returning positions instead of levels:
    (position of the valley floor, position of the peak where it was recovered).

    For a series x, each bar is (x[birth], x[death]). Written this way a bar's
    length x[death] - x[birth] can be differentiated with respect to x: the
    positions are found from the current values, and the length is then a
    plain difference of two entries. Used by study 14 to learn the filter.
    """
    x = [float(v) for v in levels]
    n = len(x)
    root, floor, pairs = [-1] * n, [0] * n, []
    for i in sorted(range(n), key=x.__getitem__):
        root[i], floor[i] = i, i
        for j in (i - 1, i + 1):
            if 0 <= j < n and root[j] >= 0:
                a, b = i, j
                while root[a] != a:
                    a = root[a]
                while root[b] != b:
                    b = root[b]
                if a == b:
                    continue
                young, old = (a, b) if x[floor[a]] >= x[floor[b]] else (b, a)
                if x[i] > x[floor[young]]:
                    pairs.append((floor[young], i))
                root[young] = old
    return pairs


def rings(distance, min_life=0.0):
    """H1 bars that last longer than `min_life`, each with one loop of stocks that forms it.

    Returns a list of (birth, death, members). A ring is born when a link closes a loop: the loop given here is
    that link plus the shortest path (by distance) between its two stocks through links that already exist.
    It is one representative of the ring; a ring can be drawn through other stocks too. Ripser works in single
    precision, so links are matched in single precision; a ring whose closing link cannot be traced (ties) is
    left out (rare).
    """
    from scipy.sparse.csgraph import shortest_path
    h1 = ripser(distance, distance_matrix=True, maxdim=1)["dgms"][1]
    off = distance.astype(np.float32) + np.diag(np.full(len(distance), np.inf, dtype=np.float32))
    out = []
    for birth, death in h1[(h1[:, 1] - h1[:, 0]) > min_life]:
        found = None
        for i, j in np.argwhere(np.triu(off == np.float32(birth))):
            for below in (off < off[i, j], off <= off[i, j]):
                graph = np.where(below, off, 0).astype(float)
                graph[i, j] = graph[j, i] = 0
                _, before = shortest_path(graph, directed=False, indices=i, return_predecessors=True)
                if before[j] >= 0:
                    path, k = [j], j
                    while k != i:
                        k = before[k]
                        path.append(k)
                    found = sorted(int(m) for m in path)
                    break
            if found:
                break
        if found:
            out.append((float(birth), float(death), found))
    return out


def bars_with_links(distance):
    """Every H1 bar with the two links that make it (study 54).

    In this filtration every birth and death value is the length of one link (pair of stocks), so each bar names
    two pairs: the birth link, whose arrival closes the loop, and the closing link, whose arrival fills it in (the
    longest side of the last triangle that fills the hole). Unlike the loop drawn through a ring (`rings`), which is
    one of many valid drawings, both links are unique when no two distances are equal.

    Returns birth, death (n,) and birth_link, closing_link (n, 2) as row/column indices into `distance`; a link is
    (-1, -1) if its value matches no pair or more than one (ties, rare). Matched in single precision, as ripser works.
    """
    h1 = ripser(distance, distance_matrix=True, maxdim=1)["dgms"][1]
    iu = np.triu_indices(len(distance), 1)
    values = distance.astype(np.float32)[iu]
    order = np.argsort(values, kind="stable")
    ordered = values[order]

    def link(v):
        lo, hi = np.searchsorted(ordered, np.float32(v), "left"), np.searchsorted(ordered, np.float32(v), "right")
        if hi - lo != 1:
            return (-1, -1)
        k = order[lo]
        return (int(iu[0][k]), int(iu[1][k]))

    birth_link = np.array([link(b) for b in h1[:, 0]], dtype=int).reshape(-1, 2)
    closing_link = np.array([link(d) for d in h1[:, 1]], dtype=int).reshape(-1, 2)
    return h1[:, 0].astype(float), h1[:, 1].astype(float), birth_link, closing_link
