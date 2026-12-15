"""Study 58. Reproduce the latest portfolio and audit its hedges and execution.

Run with TDAEQ_UNIVERSE unset, after s58_geometry.py and s58_signals.py.
The strategy can only hold members of the original 200.
"""
from dataclasses import replace
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tdaeq import data, evaluate, extended, late_day, signals
from s28_plain_blend import nearest_weight, plain_groups
from s35_day_night_costs import SEC_BPS, per_day, spread_tables
from s41_headline import calendar_proxy, vwap_350_400
from s42_independent_review import final_bar_and_open_volume
from s58_geometry import OUT, RESULTS, REPS, SEED
from s58_signals import FILE

REF = RESULTS / 's52_headline_late_volume'
BASE = 'prior'
PAIRS = [('prior','filings'), ('prior','pca'), ('prior','plain'), ('prior','no_volume'),
         ('liquid','prior'), ('liquid_pca','pca'), ('liquid','liquid_pca'),
         ('H0_503','H0_200'), ('H0_503','three_503'), ('fit_503','fit_200')]


def periods(dates):
    past = dates < data.FIRST_UNSEEN
    return {'history': past, 'before 2024': past & (dates < data.SPLIT),
            'from 2024': past & (dates >= data.SPLIT), 'extension': ~past}


def hedge_check(ctx, parts, days):
    # Inner products with unit length columns avoid arbitrary PCA column scales.
    rows = []
    for t in days:
        g = ctx.group[t]
        pc = np.nan_to_num(ctx.loadings[t, :, :15].astype(float))
        pc /= np.linalg.norm(pc, axis=0)
        for rule, h in parts.items():
            x = h[t]
            exposure = np.bincount(g[g >= 0], weights=x[g >= 0])
            rows.append(dict(rule=rule, gross=abs(x).sum(), cash=abs(x.sum()),
                             spy=abs(x @ np.nan_to_num(ctx.beta[t])),
                             group_l1=abs(exposure).sum(), largest_group=abs(exposure).max(),
                             largest_pc=abs(x @ pc).max()))
    df = pd.DataFrame(rows)
    assert df[['cash', 'spy']].max().max() < 1e-9
    # The group half is inactive when fewer than 30 group members remain.
    assert np.allclose(df[df.rule != 'H0'].gross, 1)
    assert (np.isclose(df.gross, 0) | np.isclose(df.gross, 1)).all()
    assert df[df.rule == 'H0'].largest_group.max() < 1e-9
    assert df[df.rule == 'PCA'].largest_pc.max() < 1e-9
    df.groupby('rule').agg(['median', 'max']).to_csv(OUT/'exposures.csv')


def liquidity_factor(table, panel):
    q = table['close-10']['quoted_half'].unstack('symbol').reindex(columns=panel.symbols)
    # Never backfill a quarter when setting a position.
    raw = q.reindex(panel.dates.to_period('Q') - 1).to_numpy()
    m = np.ones_like(raw)
    for t, v in enumerate(raw):
        ok = np.isfinite(v)
        if ok.sum() > 1:
            m[t, ok] -= late_day.centred_ranks_ties(v[ok])
    return m


def sample_check(raw, ctx, H, costs):
    """Direct 3:50 snapshots vs the quarter medians on identical dollar positions."""
    rows = []
    d = raw[raw.moment == 'close-10'].copy()
    d['date'] = pd.to_datetime(d.date)
    for k in ['effective', 'quoted']:
        f = d.pivot(index='date', columns='symbol', values=k+'_half')
        arr = f.reindex(index=ctx.dates, columns=ctx.panel.symbols).to_numpy()
        for j, date in enumerate(ctx.dates):
            if date not in f.index or date >= data.FIRST_UNSEEN:
                continue
            ok = np.isfinite(arr[j])
            weight = abs(H[j, ok])
            if weight.sum() == 0:
                continue
            day = weight @ arr[j, ok]/weight.sum()
            quarter = weight @ costs[k][j, ok]/weight.sum()
            rows.append(dict(date=date, cost=k, coverage=weight.sum(), direct=day,
                             quarter=quarter, difference=day-quarter))
    df = pd.DataFrame(rows)
    df.to_csv(OUT/'sampled_spreads.csv', index=False)
    out = []
    for period, use in periods(pd.DatetimeIndex(df.date)).items():
        for cost, group in df[use].groupby('cost'):
            point, lo, hi = evaluate.mean_ci(group.difference.to_numpy(), 12, REPS, SEED)
            out.append(dict(period=period, cost=cost, days=len(group), coverage=group.coverage.mean(),
                            direct=group.direct.mean(), quarter=group.quarter.mean(), diff=point,
                            low=lo, high=hi, median=group.direct.median(), maximum=group.direct.max()))
    pd.DataFrame(out).to_csv(OUT/'spread_check.csv', index=False)


def capacity(h, price, volume):
    amount = abs(h) * 1e8
    ok = (amount > 0) & np.isfinite(price) & (volume > 0)
    frac = amount[ok]/price[ok]/volume[ok]
    return dict(coverage=amount[ok].sum()/amount.sum(), median=np.median(frac), p95=np.quantile(frac, .95),
                dollars_over_10pct=amount[ok][frac > .1].sum()/amount[ok].sum(),
                dollars_over_100pct=amount[ok][frac > 1].sum()/amount[ok].sum())


def bootstrap(x, indices):
    """Statistics of bootstrap samples via row counts, same draws for all books."""
    counts = np.array([np.bincount(i, minlength=len(x)) for i in indices], float)
    a = counts @ x / len(x)
    sd = np.sqrt(np.maximum(0, (counts @ (x*x) - len(x)*a*a) / (len(x)-1)))
    return a, np.sqrt(252)*a/sd


def summarize(df, pairs, prefix=""):
    """All returns and costs in daily basis points, except annualized Sharpe."""
    rows, paired = [], []
    for period, choose in periods(df.index).items():
        sub = df.loc[choose]
        n = len(sub)
        means, sds = sub.mean(), sub.std()
        sharpe = np.sqrt(252)*means/sds
        if period != 'extension':
            ix = evaluate.block_resamples(n, 60, REPS, SEED)
            mean_draws, sh_draws = bootstrap(sub.to_numpy(), ix)
        for j, (book, kind) in enumerate(df.columns):
            r = dict(period=period, days=n, book=book, metric=kind, bps=means.iloc[j], sd=sds.iloc[j])
            if period != 'extension':
                r.update(sharpe=sharpe.iloc[j])
                r['low'], r['high'] = np.quantile(mean_draws[:, j], [.025, .975])
                r['sh_low'], r['sh_high'] = np.quantile(sh_draws[:, j], [.025, .975])
            rows.append(r)
        if period == 'extension':
            continue
        for lhs, rhs in pairs:
            for metric in df.columns.get_level_values(1).unique():
                i, j = (df.columns.get_loc((book, metric)) for book in (lhs, rhs))
                lo, hi = np.quantile(mean_draws[:, i] - mean_draws[:, j], [.025,.975])
                slo, shi = np.quantile(sh_draws[:, i] - sh_draws[:, j], [.025,.975])
                paired.append(dict(period=period, lhs=lhs, rhs=rhs, metric=metric,
                                   bps=means.iloc[i]-means.iloc[j], low=lo, high=hi,
                                   sharpe=sharpe.iloc[i]-sharpe.iloc[j], sh_low=slo, sh_high=shi))
    perf = pd.DataFrame(rows)
    perf.to_csv(OUT/(prefix+'performance.csv'), index=False)
    pd.DataFrame(paired).to_csv(OUT/(prefix+'paired.csv'), index=False)
    hist = df.loc[df.index < data.FIRST_UNSEEN]
    annual = hist.groupby(hist.index.year)
    table = pd.concat({'bps': annual.mean(), 'sharpe': np.sqrt(252)*annual.mean()/annual.std()}, axis=1)
    table.to_csv(OUT/(prefix+'annual.csv'))
    print(perf.query("period == 'history' and metric == 'effective'").round(4).to_string(index=False))


def main():
    assert not data.UNIVERSE
    ctx = late_day.load()
    p, t, dates = ctx.panel, ctx.days, ctx.dates
    seen = dates < data.FIRST_UNSEEN
    fast, night = late_day.official_outcomes(ctx)
    events = data.corporate_actions(p)
    allowed = (ctx.group != signals.NOT_USED) & np.isfinite(ctx.sigma) & np.isfinite(ctx.signal)
    eligible = allowed & ~events
    expected = np.flatnonzero((np.isfinite(ctx.intraday['price_10']).sum(1) >= 50) & allowed.any(1))
    np.testing.assert_array_equal(t, expected[expected < len(p.dates)-1])
    # Check against the original outcome-dependent code, then remove that dependency.
    c = replace(ctx, outcome=np.where(events, np.nan, 0.))
    audit = dict(history_days=int(seen.sum()), extension_days=int((~seen).sum()),
                 candidate_stock_days=int(allowed[t][seen].sum()),
                 action_exclusions=int((allowed & events)[t][seen].sum()),
                 unknown_returns=int((eligible & ~np.isfinite(fast))[t][seen].sum()))
    filing, _, _ = late_day.earnings_nights(ctx)
    prior = calendar_proxy(p.dates, filing, 1)
    m = late_day.late_volume_weight(c)
    near = late_day.nearest_peer_weight(c)
    avg = plain_groups(c)[1]
    v, volume, _ = final_bar_and_open_volume(p)
    np.testing.assert_allclose(v, vwap_350_400(c), equal_nan=True)
    entry = v[t]
    price_ratio = p.close_raw[t]/entry
    y = price_ratio*(1+night[t])-1
    to_close = price_ratio - 1
    after_close = price_ratio * night[t]
    np.testing.assert_allclose(to_close+after_close, y, atol=1e-14)
    official = extended.load(p)['official_open'][t+1]
    audit['unfilled_stock_days'] = int((eligible[t] & ~np.isfinite(entry))[seen].sum())
    print('Eligibility', audit)
    raw, table = spread_tables(p)
    costs = {key: per_day(table, p, p.dates, ('close-10', key+'_half'))[t] for key in ('effective','quoted')}
    tilt = liquidity_factor(table, p)
    print('Spread tables ready')
    original = pd.read_csv(REF/'daily_returns.csv', index_col=0, parse_dates=True)
    assert dates.equals(original.index)
    report = json.loads((REF/'report.json').read_text())
    books, caps = {}, []

    def parts(exclude, weight, signal=None):
        kwargs = dict(exclude=exclude, signal=signal, form='rank' if signal is None else 'rank_ties')
        a = late_day.holdings(c, 'TDA', weight=near*weight, **kwargs)
        b = late_day.holdings(c, 'PCA', weight=weight, **kwargs)
        return a, b, late_day.blend(a, b)

    def add(name, holding):
        h = holding[t]
        np.testing.assert_allclose(abs(h).sum(1), 1, atol=1e-10)
        assert abs(h.sum(1)).max() < 1e-9
        assert abs(np.nansum(h*ctx.beta[t], axis=1)).max() < 1e-9
        assert not np.any((h != 0) & (~np.isfinite(y)) & np.isfinite(entry))
        w = abs(h)*np.isfinite(entry)
        pnl = lambda r: 1e4*np.nansum(h*r, axis=1)
        gross = pnl(y)
        fee = SEC_BPS*w.sum(1)
        spread = {k: np.nansum(w*arr, axis=1) for k, arr in costs.items()}
        extra = 2*.001*1e4*np.nansum(w/entry, axis=1)
        eff = gross - fee - spread['effective']
        books[name] = pd.DataFrame(dict(gross=gross, to_close=pnl(to_close), after_close=pnl(after_close),
                                        effective=eff, quoted=gross-fee-spread['quoted'],
                                        effective_plus_01c=eff-extra), index=dates)
        np.testing.assert_allclose(books[name].to_close + books[name].after_close, gross, atol=1e-10)
        if name in ('filings','prior','liquid','pca','liquid_pca'):
            for period, mask in periods(dates).items():
                caps.append(dict(book=name, period=period,
                                 **capacity(h[mask], entry[mask], volume[t+1][mask])))
        print(name, round(gross[seen].mean(), 4), round(evaluate.sharpe(eff[seen]), 4))

    a, b, full = parts(filing, m)
    official_ctx = replace(ctx, outcome=fast)
    orig_hold = late_day.recommended(official_ctx)
    audit['holding_max_difference'] = float(np.max(abs(orig_hold-full)))
    np.testing.assert_allclose(orig_hold, full, atol=1e-12)
    hedge_check(c, {'H0': a, 'PCA': b, 'blend': full}, t[seen])
    audit['H0_inactive'] = [str(x.date()) for x in dates[seen & (abs(a[t]).sum(1) == 0)]]
    add('filings', full)
    audit['missing_auction_weight'] = float(np.mean((abs(full[t])*~np.isfinite(official)).sum(1)[seen]))
    for label, i, rebuilt in [('fast', 0, np.nansum(full[t]*fast[t], axis=1)),
                              ('worked', 3, books['filings'].gross.to_numpy()/1e4)]:
        error = np.max(abs(rebuilt-original.iloc[:,i].to_numpy()))
        assert error < 1e-12
        audit[label+'_max_error'] = float(error)
    exact_cost = SEC_BPS + np.nansum(abs(full[t])*costs['effective'], axis=1)
    audit['s52_net_sharpe'] = evaluate.sharpe((books['filings'].gross-exact_cost)[seen])
    np.testing.assert_allclose(audit['s52_net_sharpe'], report['costs']['worked 3:50-4:00']['effective spread']['net_sharpe'])
    _, pca, baseline = parts(prior, m)
    add(BASE, baseline)
    add('pca', pca)
    sample_check(raw, c, baseline[t]*np.isfinite(entry), costs)
    rival = late_day.holdings(replace(c, group=avg), 'TDA', exclude=prior, weight=nearest_weight(c, avg)*m)
    add('plain', late_day.blend(rival, pca))
    add('no_volume', parts(prior, np.ones_like(m))[2])
    _, pca_tilt, both_tilt = parts(prior, m*tilt)
    add('liquid', both_tilt)
    add('liquid_pca', pca_tilt)
    pairs = PAIRS.copy()
    with np.load(FILE) as new:
        for name in new.files:
            sig = new[name]
            assert np.isfinite(sig[t][allowed[t]]).all()
            add(name, parts(prior, m, sig)[2])
            pairs.append((name, BASE))
    df = pd.concat(books, axis=1)
    assert np.isfinite(df).all().all()
    df.to_csv(OUT/'daily_bps.csv',float_format='%.10g')
    pd.DataFrame(caps).to_csv(OUT/'capacity.csv',index=False)
    (OUT/'audit.json').write_text(json.dumps(audit, indent=2, allow_nan=False)+'\n')
    summarize(df, pairs)


if __name__ == '__main__':
    main()
