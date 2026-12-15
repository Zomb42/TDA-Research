"""Study 58. Other stocks are inputs only. No portfolio outcomes are read here."""
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tdaeq import clusters, data, factors, signals
from s58_geometry import CACHE, OUT, local_weights

FILE = OUT / 'rank_signals.npz'
OTHER_INTRADAY = 'equity_intraday_rest_2017_2026-12-04'


def rank(x):
    return (rankdata(x) - .5)/len(x) - .5


def peer_adjust(ranks, group):
    """Each stock minus its other group members. Retain own score if ungrouped."""
    own = ranks.copy()
    good = group >= 0
    labels = group[good]
    sums, counts = np.bincount(labels, ranks[good]), np.bincount(labels)
    use = counts[labels] > 1
    ix = np.flatnonzero(good)[use]
    own[ix] -= (sums[group[ix]] - ranks[ix])/(counts[group[ix]] - 1)
    return own


def build():
    assert not data.UNIVERSE
    a, b = data.ALL_PARTS
    p = data.load_panel(data.ALL, fix_corporate_actions=True)
    s = []
    for v, intraday in zip((a, b), (data.LATEST_INTRADAY, OTHER_INTRADAY)):
        panel = data.load_panel(v)
        raw = data.load_intraday(panel, vintage=intraday)
        assert p.dates.equals(panel.dates)
        s.append(np.log(raw['price_10']/raw['vwap_10']))
    n = s[0].shape[1]
    assert n == 200
    s = np.hstack(s)
    g = np.load(CACHE/f'late_day_{a}.npz')['group']
    avg = np.load(CACHE/f'plain_groups_daily_{a}.npz')['matched']
    all_g = np.load(CACHE/f'groups_{data.ALL}.npz')['group']
    out = {k: np.full_like(g, np.nan, dtype=float) for k in
           ['H0_200', 'average_200', 'H0_503', 'three_503', 'fit_200', 'fit_503']}
    for t in range(data.MIN_HISTORY, len(p.dates)-1):
        if np.isfinite(s[t, :n]).sum() < 50:
            continue
        # Keep the same target eligibility and require a valid price signal for every input.
        obs = np.isfinite(s[t]) & (all_g[t] != signals.NOT_USED)
        obs[:n] &= g[t] != signals.NOT_USED
        cols = np.flatnonzero(obs)
        if (cols < n).sum() < 30:
            continue
        hist = p.returns[t-252:t, cols]
        assert np.isfinite(hist).all()
        geo = factors.geometry(hist, p.market[t-252:t])
        count = (cols < n).sum()
        dest = cols[:count]
        I = np.arange(count)
        for sz in (200, 503):
            m = count if sz == 200 else len(cols)
            r = rank(s[t, cols[:m]])
            group = g[t, dest] if sz == 200 else all_g[t, cols]
            out[f'H0_{sz}'][t, dest] = peer_adjust(r, group)[:count]
            if sz == 200:
                out['average_200'][t, dest] = peer_adjust(r, avg[t, dest])
            corr = geo.corr[:m, :m]
            sim = corr[:count].copy()
            sim[I, I] = -np.inf
            order = np.argsort(-sim, axis=1)[:, :10]
            assert (order != I[:, None]).all()
            if sz == 503:
                out['three_503'][t, dest] = r[:count] - r[order[:, :3]].mean(axis=1)
            # Targets are the first 'count' rows, every other row is skipped.
            idx = list(order) + [()]*(m-count)
            w = local_weights(corr, idx)[:count]
            out[f'fit_{sz}'][t, dest] = r[:count] - w @ r
        if t % 500 == 0:
            print('Through', p.dates[t].date())
    for val in out.values():
        assert np.array_equal(np.isfinite(val), np.isfinite(out['H0_200']))
    np.savez_compressed(FILE, **out)


if __name__ == '__main__':
    build()
