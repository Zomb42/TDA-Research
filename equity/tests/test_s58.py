"""Small independent checks for study 58. No stored market data is required."""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import nnls
from scipy.cluster.hierarchy import cut_tree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'studies'))
from s58_geometry import clusters, factors, local_weights, match_average, scores
from s58_portfolio import bootstrap, evaluate
from s58_costs import portfolio, threshold_book
from s58_signals import peer_adjust
from s58_tracks import shared


def test_nearest_fit_direct():
    rng = np.random.default_rng(125)
    x = rng.normal(size=(252, 28))
    x[1:, :] += .5*x[1:, :1]
    z = (x-x.mean(0))/x.std(0, ddof=1)
    c = z.T @ z / 251
    peers = np.argsort(np.eye(28)*3-c, axis=1)[:, :10]
    w = local_weights(c, peers)
    assert (np.diag(w) == 0).all()
    for i, idx in enumerate(peers):
        aug = np.vstack([z[:, idx]/np.sqrt(251), .5*np.eye(10)])
        direct = nnls(aug, np.r_[z[:, i]/np.sqrt(251), np.zeros(10)])[0]
        np.testing.assert_allclose(w[i, idx], direct/direct.sum(), atol=1e-9)
    future = rng.normal(size=(20, 28))
    cor, mse = scores(future, future @ w.T)
    assert np.isclose(cor[1], np.corrcoef(future[:,1], future @ w[1])[0,1])
    assert np.isclose(mse[1], np.mean((future[:,1]-future @ w[1])**2))


def test_average_links():
    rng = np.random.default_rng(2)
    d = factors.corr_to_distance(np.corrcoef(rng.normal(size=(52, 75))))
    ks = np.arange(20, len(d))
    labs = cut_tree(clusters.tree(d, 'average'), n_clusters=ks)
    groups = [clusters.same_group(l) for l in labs.T]
    counts = np.array([a.any(axis=1).sum() for a in groups])
    for target in [15, 20, 29, 40]:
        actual = clusters.same_group(match_average(d, target))
        assert (actual == groups[np.argmin(abs(counts-target))]).all()


def test_group_and_link_exclusions():
    a = np.array([1., 2., 3., -1., -4.])
    np.testing.assert_allclose(peer_adjust(a, np.array([0,0,0,-1,2])), [-1.5,0,1.5,-1,-4])
    x = np.array([[1,2,-1,-1],[3,4,5,6]])
    y = np.array([[-1,-1,3,4],[7,8,4,9]])
    assert list(shared(x,y)) == [False,True]


def test_stationarity_and_neutrality():
    rng = np.random.default_rng(22)
    for _ in range(20):
        s = rng.uniform(-.5,.5,80)
        w = np.exp(rng.normal(size=80))
        X = np.column_stack([np.ones(80), rng.normal(size=(80, 5))])
        h0 = threshold_book(s, X, w, np.zeros(80))
        np.testing.assert_allclose(h0, portfolio.neutral_book(s, X, w)[0], atol=1e-9)
        d = rng.uniform(.1,.3,80)
        h = threshold_book(s, X, w, d)
        assert np.isclose(abs(h).sum(), 1)
        assert abs(X.T @ h).max() < 1e-8
        # Recover the positive pre-normalization scale and multipliers independently.
        active = h != 0
        A = np.column_stack([X,-h/w])
        beta = np.linalg.lstsq(A[active], (s + d*np.sign(h))[active], rcond=None)[0]
        assert beta[-1] > 0
        np.testing.assert_allclose(A[active] @ beta, (s+d*np.sign(h))[active], atol=1e-7)
        assert (abs((s-A @ beta)[~active]) <= d[~active]+1e-7).all()
        assert not threshold_book(s, X, w, np.ones_like(s)).any()


def test_paired_resampling():
    rng = np.random.default_rng(10)
    x = rng.normal(size=(100, 8))
    ix = evaluate.block_resamples(100, 17, 50, 12)
    means, sr = bootstrap(x, ix)
    raw = x[ix]
    np.testing.assert_allclose(means, raw.mean(1))
    np.testing.assert_allclose(sr, np.sqrt(252)*raw.mean(1)/raw.std(1,ddof=1))


if __name__ == '__main__':
    for name, func in list(globals().items()):
        if name.startswith('test_'):
            func()
            print('ok', name)
