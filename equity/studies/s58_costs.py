"""Study 58 follow-up. A cost penalty inside the neutral book, not a filter applied afterward."""
from dataclasses import replace
import numpy as np
import pandas as pd
from s58_geometry import OUT, data, factors, signals
from tdaeq import late_day, portfolio
from s58_portfolio import (calendar_proxy, capacity, final_bar_and_open_volume, periods,
                           SEC_BPS, spread_tables, per_day, summarize)


def threshold_book(s, X, w, width):
    """Minimize .5 sum(h²/w) + s'h + sum(width |h|) subject to X'h=0, then scale.

    The dual solves a weighted regression with an insensitive region.
    QR orthogonalization makes the gradient 1-Lipschitz. Newton's method
    on the active rows, with a backtracking step for changing active sets.
    """
    root = np.sqrt(w/w.mean())
    Q, _ = np.linalg.qr(X*root[:, None], mode='reduced')
    y, d = s*root, width*root
    coef = Q.T @ y

    def state(b):
        r = y - Q @ b
        return np.sign(r)*np.maximum(abs(r)-d, 0)

    for _ in range(100):
        residual = state(coef)
        u = Q.T @ residual
        h = -root*residual
        size = abs(h).sum()
        if size < 1e-11:
            return np.zeros_like(h)
        if abs(u).max() < min(1e-10, 1e-11*size):
            h /= size
            assert abs(X.T @ h).max() < 1e-8
            return h
        A = Q[residual != 0]
        direction = np.linalg.lstsq(A, residual[residual != 0], rcond=1e-10)[0]
        old = residual @ residual
        for _ in range(24):
            nxt = state(coef+direction)
            if nxt @ nxt <= old - 1e-4*(u @ direction) + 1e-15:
                coef += direction
                break
            direction /= 2
        else:
            coef += u
    raise ValueError('Neutral regression did not converge')


def threshold_halves(c, exclude, prior_cost):
    m = late_day.late_volume_weight(c)
    near = late_day.nearest_peer_weight(c)
    a, b = np.zeros_like(m), np.zeros_like(m)
    for j, t in enumerate(c.days):
        ok = (c.group[t] != signals.NOT_USED) & np.isfinite(c.signal[t]) & np.isfinite(c.sigma[t]) & ~exclude[t]
        for grouped in [True, False]:
            use = ok.copy()
            if grouped:
                use &= c.group[t] >= 0
                labs, counts = np.unique(c.group[t, use], return_counts=True)
                use &= np.isin(c.group[t], labs[counts >= 2])
            if use.sum() < 30:
                continue
            beta = c.beta[t, use]
            w = m[t, use] / c.sigma[t, use]**2
            if grouped:
                X = factors.group_exposures(c.group[t, use], beta)
                w *= near[t, use]
            else:
                X = np.column_stack([np.ones(use.sum()), beta, c.loadings[t, use, :15]])
            s = late_day.centred_ranks(c.signal[t, use])
            width = prior_cost[t, use]/6
            if j % 100 == 0:
                zero = threshold_book(s, X, w, np.zeros_like(width))
                np.testing.assert_allclose(zero, portfolio.neutral_book(s, X, w)[0], atol=1e-10)
            result = threshold_book(s, X, w, width)
            (a if grouped else b)[t, use] = result
    return a, b


def main():
    assert not data.UNIVERSE
    c = late_day.load()
    t, p, dates = c.days, c.panel, c.dates
    _, night = late_day.official_outcomes(c)
    cal = calendar_proxy(p.dates, late_day.earnings_nights(c)[0], 1) | data.corporate_actions(p)
    _, table = spread_tables(p)
    q = table['close-10']['effective_half'].unstack('symbol').reindex(columns=p.symbols)
    q = q.apply(lambda r: r.fillna(r.median()), axis=1)
    predicted = q.reindex(p.dates.to_period('Q') - 1).fillna(.75).to_numpy()
    cost = predicted + SEC_BPS + 20/c.intraday['price_10']
    a, b = threshold_halves(c, cal, cost)
    flat = np.zeros_like(cost)
    for i in t:
        valid = (c.group[i] != signals.NOT_USED) & np.isfinite(c.signal[i]) & np.isfinite(c.sigma[i]) & ~cal[i]
        flat[i] = np.median(cost[i, valid])
    a1, b1 = threshold_halves(c, cal, flat)
    dummy = replace(c, outcome=np.zeros_like(c.outcome))
    m = late_day.late_volume_weight(dummy)
    b0 = late_day.holdings(dummy, 'PCA', exclude=cal, weight=m)
    a0 = late_day.holdings(dummy, 'TDA', exclude=cal, weight=late_day.nearest_peer_weight(dummy)*m)
    books = dict(prior=late_day.blend(a0,b0), pca=b0, cost=late_day.blend(a,b), cost_pca=b,
                 flat=late_day.blend(a1,b1), flat_pca=b1)
    src = pd.read_csv(OUT/'daily_bps.csv', index_col=0, header=[0,1], parse_dates=True)
    assert dates.equals(src.index)
    entry, volume, _ = final_bar_and_open_volume(p)
    entry = entry[t]
    returns = p.close_raw[t]/entry*(1+night[t])-1
    parts = {}
    diagnostics = []
    for name, holding in books.items():
        h = holding[t]
        assert abs(h.sum(1)).max() < 1e-8
        assert abs(np.nansum(h*c.beta[t],1)).max() < 1e-8
        np.testing.assert_allclose(np.sum(abs(h),1), 1)
        assert not np.any((h != 0) & ~np.isfinite(returns) & np.isfinite(entry))
        w = abs(h)*np.isfinite(entry)
        gross = np.nansum(h*returns,1)*1e4
        fee = SEC_BPS*w.sum(1)
        delta = 20*np.nansum(w/entry,1)
        spread = {k: np.nansum(w*per_day(table,p,p.dates,('close-10',k+'_half'))[t],1)
                  for k in ['effective','quoted']}
        eff, quoted = [gross-fee-spread[k] for k in ['effective','quoted']]
        parts[name] = pd.DataFrame(dict(gross=gross, effective=eff, effective_plus_01c=eff-delta,
                                       quoted=quoted, quoted_plus_01c=quoted-delta), index=dates)
        if name in ['prior', 'pca']:
            for k in ['gross','effective','quoted','effective_plus_01c']:
                np.testing.assert_allclose(parts[name][k], src[name][k], atol=1e-7)
        for period, mask in periods(dates).items():
            diagnostics.append(dict(book=name, period=period,
                                    stocks=np.median((abs(h[mask]) > 1e-10).sum(1)),
                                    effective_stocks=np.median(1/(h[mask]**2).sum(1)),
                                    largest=np.median(abs(h[mask]).max(1)),
                                    **capacity(h[mask], entry[mask], volume[t+1][mask])))
    df = pd.concat(parts, axis=1)
    df.to_csv(OUT/'cost_daily_bps.csv', float_format='%.10g')
    caps = pd.DataFrame(diagnostics)
    caps['gross_millions_at_p95_of_10pct'] = 10/caps.p95
    caps.to_csv(OUT/'cost_capacity.csv', index=False)
    pairs = [('cost','prior'), ('cost_pca','pca'), ('cost','cost_pca'), ('cost','flat'),
             ('flat','prior'), ('cost_pca','flat_pca'), ('flat_pca','pca')]
    summarize(df, pairs, prefix='cost_')
    risk = df.xs('gross', axis=1, level=1).rolling(126, min_periods=60).std().shift(1)
    scale = risk.rdiv(risk.prior, axis=0).clip(upper=1).fillna(1)
    scaled = pd.concat({name: block.mul(scale[name], axis=0) for name, block in parts.items()}, axis=1)
    scale.to_csv(OUT/'risk_scale.csv', float_format='%.8g')
    summarize(scaled, pairs, prefix='risk_')


if __name__ == '__main__':
    main()
