"""Recreate the 5.31 and 4.15 series, verify the H0 hedge, then swap only peer selection.
Run in the tda environment with the default 200 stocks. No updates to historical artifacts.
"""
import sys
from dataclasses import replace
from pathlib import Path
import json

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tdaeq import data, evaluate, factors, late_day, clusters, signals
from s28_plain_blend import nearest_weight, plain_groups
from s30_merge_and_cut import build, persistence_groups
from s34_day_arm_checks import morning_bars
from s41_headline import calendar_proxy, vwap_350_400

RES = ROOT / 'results'
OUT = RES / 's59_slide_check'


def daily(number):
    return pd.read_csv(next(RES.glob(f's{number}_*/daily_returns.csv')), index_col=0, parse_dates=True)


def sizing(night, day):
    def risk(r):
        return r.rolling(126, min_periods=60).std().shift()
    return (risk(night) / risk(day)).fillna(1.).clip(.25, 4)


def moments(r):
    x = np.asarray(r) * 1e4
    return dict(n=len(x), mean_bp=x.mean(), sd_bp=x.std(ddof=1),
                sharpe=np.sqrt(252)*x.mean()/x.std(ddof=1))


def independent_hedge(c, signal, omitted, weight, day=False):
    """Weighted demeaning inside groups, then a scalar beta fit, independent of neutral_book."""
    from scipy.stats import rankdata
    h = np.zeros_like(signal)
    for t in c.days:
        g = c.group[t]
        take = ((g >= 0) & ~omitted[t] & np.isfinite(signal[t]) &
                np.isfinite(c.sigma[t]) & np.isfinite(c.outcome[t]))
        group, count = np.unique(g[take], return_counts=True)
        st = np.flatnonzero(take & np.isin(g, group[count > 1]))
        if len(st) < 30:
            continue
        labels = g[st]
        w = weight[t, st] / c.sigma[t, st]**2
        totals = np.bincount(labels, weights=w)[labels]
        def center(x):
            return x - np.bincount(labels, weights=w*x)[labels] / totals
        x = signal[t, st]
        s = center(rankdata(x) if day else np.argsort(np.argsort(x)).astype(float))
        b = center(c.beta[t, st])
        q = -w * (s - b * ((w*b) @ s) / ((w*b) @ b))
        h[t, st] = q / np.abs(q).sum()
    return h


def check_groups(c, single, matched):
    """Compare co-memberships, not integer label IDs. Reapply the library's five-day eligibility mask."""
    p = c.panel
    near = np.load(RES / '_cache' / f'nearest_peer_{data.LATEST}.npy')
    rows = []
    for t in c.days:
        cols = p.eligible(t)
        z = factors.geometry(p.returns[t-252:t, cols], p.market[t-252:t])
        labels = persistence_groups(clusters.tree(z.distance, 'single'), len(cols))
        use = c.group[t, cols] != signals.NOT_USED
        labels[~use] = signals.NOT_USED
        saved = c.group[t, cols]
        row = dict(date=p.dates[t], changed_pairs=int((clusters.same_group(labels) != clusters.same_group(saved)).sum()//2),
                   changed_status=int(((labels >= 0) != (saved >= 0)).sum()),
                   beta_error=np.max(abs(z.beta[use]-c.beta[t,cols[use]])),
                   nearest_error=np.max(abs((z.corr - 2*np.eye(len(cols))).max(1)[use] - near[t,cols[use]])))
        for name, g in [('H0', saved), ('cut', single[t,cols]), ('average', matched[t,cols])]:
            sizes = np.unique(g[g >= 0], return_counts=True)[1]
            row.update({name+'_largest':sizes.max(initial=0), name+'_groups':len(sizes),
                        name+'_count':sizes.sum(), name+'_within':z.corr[clusters.same_group(g)].mean()})
        rows.append(row)
    df = pd.DataFrame(rows).set_index('date')
    df.to_csv(OUT / 'group_check.csv')
    hist = df[df.index < data.FIRST_UNSEEN]
    return dict(days=len(df), pairs_changed_days=int((df.changed_pairs>0).sum()),
                eligibility_changed_days=int((df.changed_status>0).sum()),
                max_beta_error=df.beta_error.max(), max_nearest_error=df.nearest_error.max(),
                medians=hist.iloc[:,4:].median().to_dict())


def main():
    assert not data.UNIVERSE
    OUT.mkdir(exist_ok=True)
    c = late_day.load()
    p, d, ix = c.panel, c.days, c.dates
    hist = ix < data.FIRST_UNSEEN
    print(len(ix), ix[0], ix[-1])
    tonight = late_day.earnings_nights(c)[0]
    prior = calendar_proxy(p.dates, tonight, 1)
    fast, nxt = late_day.official_outcomes(c)
    worked = p.close_raw / vwap_350_400(c) * (1+nxt) - 1
    vol = late_day.late_volume_weight(c)
    m = morning_bars(c)
    lag = lambda x: np.vstack([np.full_like(x[:1], np.nan), x[:-1]])
    skip = lag((tonight | data.corporate_actions(p)).astype(float)) > 0
    oday = c.intraday['price_10']/m['v1000']-1
    sig = np.log(m['p1000'] * (p.close_adj/p.close_raw) / lag(p.close_adj))
    cd = replace(c, outcome=oday)
    fixed, matched = plain_groups(c)
    onecut, alt, _ = build(c)
    checks = {'groups':check_groups(c, onecut, matched)}
    print(checks)

    def ret(h, o):
        return pd.Series(np.nansum(h[d]*o[d], axis=1), index=ix)
    def day(cday, kind, w=None):
        return late_day.holdings(cday, kind, exclude=skip, signal=sig, weight=w, form='rank_ties')
    def legs(h, dh, ph):
        return {'day':ret(dh,oday), 'fast':ret(h,fast), 'worked':ret(h,worked),
                'proxy':ret(ph,worked)}
    def compare(h1,h2):
        return float(np.max(abs(h1[d]-h2[d])))
    blend = late_day.blend
    pc = late_day.holdings(c,'PCA',exclude=tonight,weight=vol)
    pp = late_day.holdings(c,'PCA',exclude=prior,weight=vol)
    dp = day(cd,'PCA')
    books = {'PCA':legs(pc,dp,pp)}
    near = late_day.nearest_peer_weight(c)
    for kind, group in [('H0', c.group), ('average_matched', matched), ('average100',fixed),
                        ('single_cut',onecut), ('average_persist',alt), ('H0_no_near',c.group)]:
        cc = replace(c,group=group)
        w = np.ones_like(vol) if kind=='H0_no_near' else nearest_weight(c, group)
        th = late_day.holdings(cc,'TDA',exclude=tonight,weight=vol*w)
        tp = late_day.holdings(cc,'TDA',exclude=prior,weight=vol*w)
        td = day(replace(cd,group=group),'TDA',w)
        books[kind] = legs(th,td,tp)
        books[kind+'+PCA'] = legs(blend(th,pc),blend(td,dp),blend(tp,pp))
        if kind == 'H0':
            assert np.array_equal(near, w)
            checks['independent_night_weight_error'] = compare(th, independent_hedge(c,c.signal,tonight,w*vol))
            checks['independent_day_weight_error'] = compare(td, independent_hedge(cd,sig,skip,w,True))
            dummy = replace(cd, outcome=np.zeros_like(oday))
            live = blend(day(dummy,'TDA',w),day(dummy,'PCA'))
            missing = (live[d]!=0) & ~np.isfinite(oday[d])
            checks['day_no_future_filter'] = dict(missing_held_stock_days=int(missing[hist].sum()),
                affected_dates=int(missing[hist].any(1).sum()), max_position_change=compare(live,blend(td,dp)),
                complete_dates_only=moments(ret(live,oday)[hist & ~missing.any(1)]))
            no_vol = blend(late_day.holdings(c,'TDA',exclude=tonight,weight=near),
                           late_day.holdings(c,'PCA',exclude=tonight))
            checks['old_to_new'] = {'s26':moments(daily(26).iloc[:,0].reindex(ix[hist])),
                                    'daily_open':moments(ret(no_vol,c.outcome)[hist]),
                                    'official':moments(ret(no_vol,fast)[hist])}
            checks['s37_official_error'] = float(abs(ret(no_vol,fast) -
                daily(37)['official open | TDA + PCA (recommended)'].reindex(ix)).max())
        print(kind, {k:round(moments(v[hist])['sharpe'],4) for k,v in books[kind+'+PCA'].items()})

    ref = books['H0+PCA']
    for name, b in books.items():
        for leg in ['fast','worked','proxy']:
            b[leg+'_day'] = b[leg] + sizing(b[leg],b['day'])*b['day']
            b[leg+'_shared'] = b[leg] + sizing(ref[leg],ref['day'])*b['day']
    frame = pd.DataFrame({(k,l):r for k,b in books.items() for l,r in b.items()})
    frame.to_csv(OUT / 'daily.csv')
    prev = pd.read_csv(RES/'s58_astra_audit/daily_bps.csv', header=[0,1],index_col=0,parse_dates=True)
    old52 = daily(52)
    old36 = daily(36)
    checks['max_abs_daily_errors'] = {}
    for key, series, old in [('fast',ref['fast'],old52.iloc[:,0]),('worked',ref['worked'],old52.iloc[:,3]),
            ('day',ref['day'],old36['day signal whole move (study 35) | TDA + PCA']),
            ('day_PCA',books['PCA']['day'],old36['day signal whole move (study 35) | PCA only']),
            ('proxy',ref['proxy'],prev[('prior','gross')]/1e4)]:
        old = old.reindex(ix)
        assert old.notna().all()
        checks['max_abs_daily_errors'][key] = float(abs(series-old).max())
    s52 = json.loads((RES/'s52_headline_late_volume/day_and_night.json').read_text())
    checks['s52_combined_errors'] = {k:float(abs(moments(ref[k+'_day'][hist])['sharpe'] -
            s52['night '+k+' + day']['sharpe'])) for k in ['fast','worked']}
    periods = {'history':hist, 'before_2024':ix<data.SPLIT, 'from_2024':hist & (ix>=data.SPLIT),
               'including_extension':np.ones(len(ix),bool)}
    summary = pd.DataFrame([dict(period=period, method=k, leg=l, **moments(r[mask]))
                            for (k,l),r in frame.items() for period, mask in periods.items()])
    summary.to_csv(OUT / 'performance.csv', index=False)
    diff = []
    for target in ['H0+PCA','H0']:
        for alt, b in books.items():
            if alt==target or (alt!='PCA' and ('+' in alt) != ('+' in target)):
                continue
            for leg, r in books[target].items():
                x,y = r[hist].to_numpy(),b[leg][hist].to_numpy()
                gap, lo, hi = evaluate.sharpe_difference_ci(x,y,block=60,repetitions=2000,seed=0)
                diff.append(dict(target=target, alternative=alt, leg=leg, gap=gap, low=lo, high=hi,
                                 bp_per_day=1e4*float(np.mean(x-y))))
    pd.DataFrame(diff).to_csv(OUT / 'paired.csv',index=False)
    (OUT/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    print(json.dumps(checks,indent=2))
    assert max(checks['max_abs_daily_errors'].values()) < 1e-12
    assert max(checks['s52_combined_errors'].values()) < 1e-10
    assert max(checks['independent_'+k+'_weight_error'] for k in ['night','day']) < 1e-10


if __name__ == '__main__':
    main()
