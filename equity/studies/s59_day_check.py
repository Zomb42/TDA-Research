"""Check the 10 am eligibility rule and decompose the blend's gain on both arms."""
import gzip
from s59_slide_check import (json, np, pd, OUT, data, evaluate, late_day, replace, morning_bars,
                             nearest_weight, build, plain_groups, sizing, moments)


def restore_exits(c, x, needs):
    """Read the actual ten-minute exit bar even if a previous bar had a hole."""
    p = c.panel
    path = data.dataset_folder(data.LATEST_INTRADAY) / 'raw' / 'last_half_hour'
    out = x.copy()
    for t in np.flatnonzero(needs.any(axis=1)):
        day = str(p.dates[t].date())
        files = list(path.glob(day+'*.json.gz'))
        if not files:
            continue
        assert len(files)==1
        with gzip.open(files[0]) as f:
            late = json.load(f)
        stop = pd.Timestamp(day+' '+late['close'], tz='America/New_York').tz_convert('UTC')
        for j in np.flatnonzero(needs[t]):
            for bar in late['bars'].get(p.symbols[j], []):
                if stop - pd.Timestamp(bar['t']) == pd.Timedelta(minutes=20):
                    out[t,j] = bar['c']
    return out


def main():
    c = late_day.load()
    p = c.panel
    ix = c.dates[c.dates < data.FIRST_UNSEEN]
    t = c.days[:len(ix)]
    raw = pd.read_csv(OUT/'daily.csv',header=[0,1],index_col=0,parse_dates=True).loc[ix]
    m = morning_bars(c)
    skip = np.roll(late_day.earnings_nights(c)[0] | data.corporate_actions(p), 1,axis=0)
    sig = np.log(m['p1000']*(p.close_adj/p.close_raw)/np.roll(p.close_adj,1,axis=0))
    # Only use eligibility, the 10 am signal, and the overnight mask.
    live = replace(c, outcome=np.zeros_like(sig), days=t, dates=ix)
    def at10(ctx, kind, weight=None):
        return late_day.holdings(ctx,kind,signal=sig,form='rank_ties',exclude=skip,weight=weight)
    pc = at10(live,'PCA')
    holdings = {'PCA':pc}
    cut, ap, _ = build(c)
    for k,g in [('H0',c.group), ('average_matched',plain_groups(c)[1]),('single_cut',cut),('average_persist',ap)]:
        h = at10(replace(live,group=g),'TDA',nearest_weight(c,g))
        holdings[k+'+PCA'] = late_day.blend(h,pc)
    x = c.intraday['price_10']
    entry = m['v1000']
    restored = restore_exits(c, x, np.logical_or.reduce([h!=0 for h in holdings.values()]) & ~np.isfinite(x))
    close = ~np.isfinite(restored) & np.isfinite(entry)
    price = np.where(close,p.close_raw,restored)
    missing = ~np.isfinite(entry) | ~np.isfinite(x)
    bad = ((holdings['H0+PCA']!=0) & missing)[t].any(axis=1)
    out, returns, sources = [], {}, {}
    for name, h in holdings.items():
        held = h!=0
        assert np.isfinite(price[held & np.isfinite(entry)]).all()
        sources[name] = dict(incomplete=int((held & missing).sum()),
             no_entry=int((held & ~np.isfinite(entry)).sum()),
             raw_exit=int((held & missing & np.isfinite(entry) & np.isfinite(restored)).sum()),
             close=int((held & close).sum()))
        r = pd.Series(np.nansum(h[t]*(price[t]/entry[t]-1),axis=1),index=ix)
        assert np.max(np.abs(r[~bad]-raw[name,'day'][~bad])) < 1e-12
        returns[name,'day'] = r
        for leg in ['fast','worked','proxy']:
            night = raw[name,leg]
            returns[name,leg+'_day'] = night + sizing(night,r)*r
        for leg in ['day','fast_day','worked_day','proxy_day']:
            new = returns[name,leg]
            old = raw[name,leg]
            gap,lo,hi = evaluate.sharpe_difference_ci(new,old,60,2000,0)
            out.append(dict(method=name,leg=leg,old=moments(old)['sharpe'],**moments(new),
                change=gap,low=lo,high=hi,original_on_complete_dates=moments(old[~bad])['sharpe']))
    pd.DataFrame(returns).to_csv(OUT/'day_recheck_daily.csv')
    pd.DataFrame(out).to_csv(OUT/'day_recheck.csv',index=False)
    (OUT/'day_sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    print(sources, pd.DataFrame(out).query('leg=="fast_day"').round(4).to_string(index=False))
    rows = []
    for label, series in [('original',raw),('rechecked',returns)]:
        for timing in ['fast','worked','proxy']:
            for hedge_day in ['PCA','H0+PCA']:
                for hedge_night in ['PCA','H0+PCA']:
                    n = raw[hedge_night,timing]
                    r = series[hedge_day,'day']
                    scaled = r*sizing(n,r)
                    rows.append(dict(basis=label,timing=timing,day=hedge_day,night=hedge_night,
                        correlation=n.corr(scaled),**moments(n+scaled)))
    pd.DataFrame(rows).to_csv(OUT/'attribution.csv',index=False)


if __name__=='__main__':
    main()
