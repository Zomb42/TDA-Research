"""Study 58. Recheck H1 endpoints and compare H0 peers with local regressions.

Run in the tda environment after studies 52, 55–57. Uses the saved ring and
daily group caches for the descriptive endpoint count only.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import nnls

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tdaeq import clusters, data, evaluate, factors, signals

RESULTS = Path(__file__).resolve().parents[1] / 'results'
OUT = RESULTS / 's58_astra_audit'
CACHE = RESULTS / '_cache'
REF = RESULTS / 's57_more_stocks_research'
VINTAGES = dict(zip(('200', 'rest', 'all'), (*data.ALL_PARTS, data.ALL)))
REPS, SEED = 4000, 58


def rings():
    rows = []
    for name, vintage in VINTAGES.items():
        p = data.load_panel(vintage, fix_corporate_actions=True)
        gfile = 'groups' if name == 'all' else 'late_day'
        groups = {'H0': np.load(CACHE / f'{gfile}_{vintage}.npz')['group']}
        if name != 'all':
            groups['average_s56'] = np.load(CACHE / f'plain_groups_daily_{vintage}.npz')['matched']
        rings_by_day = json.loads(str(np.load(CACHE / f'rings_{vintage}.npz')['rings']))
        # The selected list can be empty. Such a day contributes no selected bars.
        threshold = np.array([r[0][2] if (r := rings_by_day.get(str(d.date()))) else np.inf for d in p.dates])
        tab = np.load(CACHE / f'ring_links_{vintage}.npz')['bars']
        tab = tab[(tab[:, 0] < p.dates.searchsorted(data.FIRST_UNSEEN)) & (tab[:, 3:] >= 0).all(axis=1)]
        t = tab[:, 0].astype(int)
        selected = (tab[:, 2].astype('f4') - tab[:, 1].astype('f4')).astype(float) > threshold[t]
        ref = json.loads((REF / f'report_{name}.json').read_text())
        expected = ref['C4_rings' if name == 'all' else 'B_ring_formation']['A_links']
        assert selected.sum() == expected['rings']
        for side, j in [('birth', 3), ('death', 5)]:
            for rule, group in groups.items():
                a, b = (group[t, tab[:, k].astype(int)] for k in (j, j + 1))
                for label, mask in [('selected', selected), ('all', np.ones_like(selected))]:
                    x, y = a[mask], b[mask]
                    both = (x >= 0) & (y >= 0)
                    counts = dict(same=(both & (x == y)).sum(), different=(both & (x != y)).sum(),
                                  one=((x >= 0) ^ (y >= 0)).sum(), neither=((x < 0) & (y < 0)).sum())
                    assert sum(counts.values()) == len(x)
                    if label == 'selected' and rule == 'H0':
                        key = ('birth' if j == 3 else 'closing') + '_link_within_one_tda_group_pct'
                        np.testing.assert_allclose(100*counts['same']/len(x), expected[key])
                    rows.append(dict(universe=name, links=side, rule=rule, sample=label, n=len(x), **counts))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'links.csv', index=False)
    print(df.query("sample == 'selected'").to_string(index=False))


def match_average(distance, target):
    """Study 57 matched average cut, including its tie rule, without building every cut."""
    n = len(distance)
    tree = clusters.tree(distance, 'average')
    counts = (tree[:, :2] < n).sum(axis=1).cumsum()[:n-20]
    delta = abs(counts - target)
    steps = np.flatnonzero(delta == delta.min())[-1] + 1
    labels = signals.drop_singletons(clusters.cut_tree(tree, n_clusters=[n-steps])[:, 0])
    assert (labels >= 0).sum() == counts[steps-1]
    return labels


def local_weights(corr, candidates):
    """NNLS on the local correlation matrices with L2 penalty 0.25.

    The rows each represent one target and contain only other stocks.
    Solve a small equivalent least squares problem via a Cholesky factor.
    """
    n = len(corr)
    w = np.zeros((n, n))
    for i, idx in enumerate(candidates):
        if len(idx) == 0:
            continue
        assert i not in idx
        gram = corr[np.ix_(idx, idx)] + .25*np.eye(len(idx))
        L = np.linalg.cholesky(gram)
        rhs = corr[i, idx]
        coef = nnls(L.T, np.linalg.solve(L, rhs))[0]
        # Check the optimality conditions on the original problem.
        grad = gram @ coef - rhs
        assert grad.min() > -1e-7 and abs(grad @ coef) < 1e-7
        w[i, idx] = coef/coef.sum() if coef.sum() > 0 else 1/len(idx)
    assert np.allclose(w.sum(axis=1), [bool(len(idx)) for idx in candidates])
    return w


def scores(x, y):
    """Correlation and mean square error for each target. Inputs are days by stocks."""
    a, b = x - x.mean(0), y - y.mean(0)
    scale = np.sqrt((a*a).sum(0) * (b*b).sum(0))
    corr = np.divide((a*b).sum(0), scale, out=np.full(x.shape[1], np.nan), where=scale > 0)
    return corr, ((x-y)**2).mean(0)


def score_window(geo, future, rng, replicate):
    n = len(geo.corr)
    lab = clusters.hdbscan_labels(geo.distance, 2, 1)
    avg = match_average(geo.distance, (lab >= 0).sum())
    order = np.argsort(geo.distance + 9*np.eye(n), axis=1)
    group = clusters.same_group(lab)
    m = group.sum(axis=1)
    masks = {'H0': group, 'average': clusters.same_group(avg),
             'three': np.zeros_like(group)}
    masks['three'][np.arange(n)[:, None], order[:, :3]] = True
    if not replicate:
        masks['shuffle'] = clusters.same_group(rng.permutation(lab))
        masks['same_k'] = np.argsort(order, axis=1) < m[:, None]
    z = future/geo.sigma
    out = {}
    for name, mask in masks.items():
        # Avoid propagating unrelated missing prices via 0 * NaN.
        a = mask.astype(float)
        a /= np.maximum(1, a.sum(axis=1, keepdims=True))
        for scaled in ([False] if replicate else [False, True]):
            x = z if scaled else future
            pred = np.nan_to_num(x) @ a.T
            pred[(~np.isfinite(x)).astype(float) @ a.T > 0] = np.nan
            pred[:, ~mask.any(axis=1)] = np.nan
            out[name + ('_z' if scaled else '')] = scores(z, pred if scaled else pred/geo.sigma)
    if not replicate:
        for name, idx in [('local', order[:, :10]), ('H0_fit', [np.flatnonzero(r) for r in group])]:
            w = local_weights(geo.corr, idx)
            pred = np.nan_to_num(z) @ w.T
            pred[(~np.isfinite(z)).astype(float) @ w.T > 0] = np.nan
            pred[:, ~w.any(axis=1)] = np.nan
            out[name] = scores(z, pred)
    return out


def finite_mean(x):
    x = x[np.isfinite(x)]
    return x.mean() if len(x) else np.nan


def windows(p, name, replicate):
    rng = np.random.default_rng(SEED)
    for t in range(data.MIN_HISTORY, len(p.dates)-20, 20):
        if p.dates[t+20] >= data.FIRST_UNSEEN or p.is_later(t+1) != p.is_later(t+20):
            continue
        cols = p.eligible(t)
        past, fs = slice(t-252, t), slice(t+1, t+21)
        geo = factors.geometry(p.returns[past, cols], p.market[past])
        future = p.returns[fs, cols] - geo.alpha - np.outer(p.market[fs], geo.beta)
        res = score_window(geo, future, rng, replicate)
        row = dict(universe=name, start=str(p.dates[t+1].date()), period='from 2024' if p.is_later(t+1) else 'before 2024',
                   eligible=len(cols), H0_count=np.isfinite(res['H0'][0]).sum())
        top, avg, k3 = [res[k][0] for k in ('H0', 'average', 'three')]
        row['H0_minus_average'] = finite_mean(top-avg)
        a, b = (np.where(np.isfinite(r), r, k3) for r in (top, avg))
        row['all_H0_minus_average'] = finite_mean(a-b)
        row['all_undefined'] = int((~np.isfinite(a-b)).sum())
        if not replicate:
            # Every row in a comparison uses exactly the same names, including in MSE.
            names = ['H0', 'H0_z', 'three', 'three_z', 'same_k', 'same_k_z', 'local', 'H0_fit']
            common = np.isfinite([res[k][0] for k in names]).all(axis=0)
            row['common'] = int(common.sum())
            for k in names:
                row[k+'_corr'], row[k+'_mse'] = (v[common].mean() for v in res[k])
            row['H0_minus_shuffle'] = finite_mean(top-res['shuffle'][0])
            row['H0_z_minus_average_z'] = finite_mean(res['H0_z'][0]-res['average_z'][0])
            row['all_local_minus_H0'] = finite_mean(res['local'][0] - a)
            if name == 'all':
                small = cols < 200
                h = factors.geometry(p.returns[past, cols[small]], p.market[past])
                solo = score_window(h, future[:, small], rng, False)
                for k in ('H0', 'H0_z', 'three', 'local'):
                    row[k+'_expanded_minus_solo'] = finite_mean(res[k][0][small] - solo[k][0])
        yield row


def peers():
    checks, rows = [], []
    for name, vintage in VINTAGES.items():
        p0 = data.load_panel(data.CURRENT if name == '200' else vintage)
        ref = json.loads((REF / f'report_{name}.json').read_text())
        original = ref['C3_peer_quality' if name == 'all' else 'A_peer_quality']
        for period, block in pd.DataFrame(windows(p0, name, True)).groupby('period'):
            v = original[period]['TDA minus average linkage, matched cut']['value']
            now = block.H0_minus_average.mean()
            np.testing.assert_allclose(now, v, atol=1e-10)
            checks.append(dict(universe=name, period=period, n=len(block), saved=v, rebuilt=now,
                               fallback=block.all_H0_minus_average.mean(), omitted=block.all_undefined.sum()))
        print('Reproduced', name, checks[-2:])
        p = data.load_panel(vintage, fix_corporate_actions=True)
        rows.extend(windows(p, name, False))
        df = pd.DataFrame(rows)
        for u, v in [('local', 'H0_z'), ('local', 'H0_fit'), ('H0_z', 'same_k_z'), ('H0_fit', 'H0_z')]:
            for measure in ('corr', 'mse'):
                df[f'{u}_minus_{v}_{measure}'] = df[u+'_'+measure] - df[v+'_'+measure]
        df.to_csv(OUT/'windows.csv', index=False)
        pd.DataFrame(checks).to_csv(OUT/'replication.csv', index=False)
        summary = []
        for (universe, period), g in df.groupby(['universe', 'period']):
            ix = evaluate.block_resamples(len(g), 6, REPS, SEED)
            for k in g.columns[3:]:
                vals = g[k].to_numpy()
                if not np.isfinite(vals).any():
                    continue
                assert np.isfinite(vals).all()
                point = vals.mean()
                lo4, lo, hi, hi4 = np.quantile(vals[ix].mean(1), [.00625, .025, .975, .99375])
                summary.append(dict(universe=universe, period=period, windows=len(g), metric=k, value=point,
                                    low=lo, high=hi, low4=lo4, high4=hi4))
        stats = pd.DataFrame(summary)
        stats.to_csv(OUT/'peers.csv', index=False)
        print(stats.query("universe == @name and metric == 'local_minus_H0_z_corr'").to_string(index=False))


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    rings()
    peers()
