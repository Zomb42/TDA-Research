"""Read the PPTX chart caches. Recompute series from the older vintages, without rewriting the slides."""
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from unittest.mock import patch
from s59_slide_check import (np, pd, data, late_day, clusters, signals, RES, OUT, json,
                             moments, daily, replace, nearest_weight)
from s59_geometry import DECK, vintage


def old_context():
    v = vintage('11-27')
    p = v.p
    saved = np.load(RES/'_cache'/f'late_day_{v.name}.npz')
    intr = dict(np.load(data.dataset_folder('equity_intraday_2017_2026-11-27')/'compiled_v3.npz'))
    gross = np.full_like(p.open_adj,np.nan)
    gross[:-1] = p.open_adj[1:]/p.close_adj[:-1]
    y = p.close_raw/intr['price_10']*gross-1
    s = np.log(intr['price_10']/intr['vwap_10'])
    sd = np.maximum(pd.DataFrame(p.returns).rolling(252).std().shift().to_numpy(),1e-4)
    g = saved['group']
    t = np.flatnonzero((np.isfinite(intr['price_10']).sum(1)>=50) & (g!=signals.NOT_USED).any(1)
                        & np.isfinite(y).any(1) & (p.dates<data.FIRST_UNSEEN))
    return v.name,late_day.Context(p,intr,y,s,sd,g,saved['beta'],clusters.factorize(p.sectors),
                                    saved['loadings'],t,p.dates[t])


def deciles(c, skip):
    totals,counts = np.zeros(10),np.zeros(10)
    used = []
    for t in c.days:
        g = c.group[t]
        ok = np.isfinite(c.signal[t]) & np.isfinite(c.outcome[t]) & ~skip[t] & (g>=0)
        ids, n = np.unique(g[ok],return_counts=True)
        take = ok & np.isin(g,ids[n>=2])
        if take.sum()<30:
            continue
        used.append(int(take.sum()))
        def demean(s):
            x = pd.Series(s[t,take])
            return (x-x.groupby(g[take]).transform('mean')).to_numpy()
        late = demean(c.signal)
        bins = late.argsort().argsort()*10//len(late)
        totals += np.bincount(bins,weights=demean(c.outcome),minlength=10)
        counts += np.bincount(bins,minlength=10)
    return (totals/counts*1e4).round(2), int(np.median(used)), len(used)


def check():
    np.seterr(invalid='ignore',divide='ignore')
    name,c = old_context()
    p = c.panel
    with patch.object(data,'LATEST',name),patch.object(data,'EARNINGS',
             data.REPO/'market_data/datasets/equity_earnings_sec_2026-11-29/earnings_8k.csv'):
        skip = late_day.earnings_nights(c)[0]
        near = late_day.nearest_peer_weight(c)
        sector = np.where(c.group==signals.NOT_USED,signals.NOT_USED,pd.factorize(p.sectors)[0][None,:])
        sec = late_day.holdings(replace(c,group=sector),'TDA',exclude=skip,weight=nearest_weight(c,sector))
    th = late_day.holdings(c,'TDA',exclude=skip,weight=near)
    pc = late_day.holdings(c,'PCA',exclude=skip)
    blend = late_day.blend(th,pc)
    def ret(h):
        return np.nansum(h[c.days]*c.outcome[c.days],axis=1)
    def sh(x):
        return float(moments(x)['sharpe'])
    hedges = [sh(ret(h)) for h in (blend,pc,th,sec,late_day.holdings(c,'PCA',0,exclude=skip))]
    pattern,grouped,valid = deciles(c,skip)
    earlier = np.log(c.intraday['price_20']/c.intraday['vwap_20'])
    old_steps = [sh(ret(late_day.holdings(c,'TDA',signal=earlier))),sh(ret(late_day.holdings(c,'TDA'))),
                 sh(ret(late_day.holdings(c,'TDA',exclude=skip)))]
    print(hedges,pattern,old_steps)
    r26 = daily(26).loc[c.dates].iloc[:,[0,2]]
    first = daily(11)['TDA peer groups | 20 min | 3:50 pm to next open']
    r04 = daily('04')
    cc = pd.concat([r04[k+' | close to close'] for k in
                    ('TDA peer groups','Plain fine groups','Sectors','Market only')],axis=1).dropna()
    cc = cc[cc.index<data.FIRST_UNSEEN]
    both = pd.concat([first,cc.iloc[:,0]],axis=1).dropna()
    all3 = pd.concat([r26,first],axis=1).dropna()
    demo = []
    rng = np.random.default_rng(3)
    for vol in [.05,.2]:
        x = .10/252 + rng.standard_normal(1260)*vol/np.sqrt(252)
        demo.append((np.cumsum(x+.10/252-x.mean())*100)[::5].round(2))
    end = c.days[-1]
    tickers = [p.symbols.index(s) for s in ['MA','V']]
    prices = p.close_adj[end-251:end+1,tickers]
    path = lambda a: (a.cumsum()*1000).iloc[::5].round(1).to_numpy().T
    s21 = pd.read_csv(RES/'s21_combined_tuning/all_versions.csv',index_col=0)
    stage2,stage3 = [float(s21.loc[s+' | rebuild 1 | window 252 | rank | 1/var','sharpe']) for s in ('3:40','3:50')]
    stages = [sh(first.dropna().loc[:'2026-11-09']),*old_steps,hedges[2],hedges[0]]
    expected = {1:(prices/prices[0]*100).round(2)[::5].T,2:demo,3:path(cc),4:path(both),5:[pattern],
                6:[np.round(hedges,2)],7:path(all3),
                8:(r26.groupby(r26.index.year).sum()*1000).round(1).to_numpy().T,
                9:(r26.cumsum()*100).iloc[::5].round(2).to_numpy().T,10:[np.round(stages,2)]}
    rows = []
    with ZipFile(DECK/'TDA_equity_talk.pptx') as z:
        for n,exp in expected.items():
            xml = ET.fromstring(z.read(f'ppt/charts/chart{n}.xml'))
            series = xml.findall('.//{*}ser')
            assert len(series)==len(exp)
            for i,(a,s) in enumerate(zip(exp,series)):
                values = [float(x.text) for x in s.findall('./{*}val//{*}v')]
                assert len(a)==len(values), (n,i,len(a),len(values))
                for j,(x,y) in enumerate(zip(values,a)):
                    rows.append(dict(chart=n,series=i+1,point=j+1,slide=x,recomputed=y,match=abs(x-y)<1e-8))
    tab = pd.DataFrame(rows)
    tab.to_csv(OUT/'chart_values.csv',index=False)
    print(tab.groupby('chart').match.agg(['size','sum']))
    print(tab[~tab.match].head(12).to_string(index=False))
    s30 = daily(30).reindex(c.dates)
    old = dict(n=len(c.dates),hedges=hedges,median_in_deciles=grouped,decile_dates=valid,
         median_in_blend=float(np.median((blend[c.days]!=0).sum(1))),chart10=stages,
         same_vintage_ranks_fast_skip=old_steps,study21_comparison=[stage2,stage3],
         s26_error=float(np.max(np.abs(ret(blend)-r26.iloc[:,0].to_numpy()))),
         s26_slow=sh(r26.iloc[:,1]),s30_TDA=sh(s30.iloc[:,1]),s30_cut=sh(s30.iloc[:,4]),
         fast_fraction_up=float((r26.iloc[:,0]>0).mean()),chart7_common_days=len(all3),
         plotted_last_day=str(all3.iloc[::5].index[-1].date()),last_day=str(c.dates[-1].date()),
         yearly_pct=expected[8].tolist(),total_pct=(r26.sum()*1000).tolist())
    (OUT/'deck.json').write_text(json.dumps(old,indent=2)+'\n')
    print(old)
    assert tab.match.all() and old["s26_error"] < 1e-12


if __name__=='__main__':
    check()
