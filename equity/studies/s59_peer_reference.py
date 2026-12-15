"""Recompute studies 57 and 58 with direct file reads, single linkage and study 30 selection.
Does not call any study 57, 58, 59 or shared data/geometry/scoring functions.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, cut_tree
from scipy.spatial.distance import squareform
from scipy.optimize import nnls
from s30_merge_and_cut import persistence_groups

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT/'equity/results'


def read(u, corrected):
    prefix = 'expanded' if u=='200' else 'rest'
    when = '11-09' if u=='200' and not corrected else '12-04'
    folder = ROOT/f'market_data/datasets/equity_daily_{prefix}_2016_2026-{when}'
    table = pd.read_csv(folder/'returns_log.csv',index_col=0).iloc[1:]
    spy = table.pop('SPY').values
    if corrected:
        def closes(which):
            bars = pd.read_csv(folder/f'bars_{which}.csv',usecols=['date','symbol','c'])
            return bars.pivot(index='date',columns='symbol',values='c').reindex_like(table)
        step = np.log(closes('all')/closes('raw')).diff().abs()>.03
        table = table.mask(step & table.notna(),pd.Series(spy,index=table.index),axis=0)
    return table.index,table.to_numpy(),spy


def mean_other(y,labels):
    v = np.full_like(y,np.nan)
    for label in np.unique(labels[labels>=0]):
        idx = np.where(labels==label)[0]
        if len(idx)>=2:
            v[:,idx] = (y[:,idx].sum(1,keepdims=True)-y[:,idx])/(len(idx)-1)
    return v


def cor(y,v):
    a = y-y.mean(0)
    b = v-v.mean(0)
    with np.errstate(invalid='ignore',divide='ignore'):
        return np.sum(a*b,axis=0)/np.linalg.norm(a,axis=0)/np.linalg.norm(b,axis=0)


def independent(u,corrected):
    dates,returns,spy = read(u,corrected)
    for t in range(272,len(dates)-20,20):
        if dates[t+20]>'2026-11-09' or (dates[t+1]<'2024')!=(dates[t+20]<'2024'):
            continue
        good = np.isfinite(returns[t-272:t]).all(0)
        past = returns[t-252:t,good]
        m = spy[t-252:t]
        b = (m-m.mean()) @ (past-past.mean(0))/np.sum((m-m.mean())**2)
        a = past.mean(0)-m.mean()*b
        err = past-a-np.outer(m,b)
        std = np.clip(err.std(0,ddof=1),1e-4,None)
        z = (err-err.mean(0))/std
        # Use pairwise dot products of standardized rows, also valid for flat histories.
        d = np.sqrt(np.maximum(0,2-2*(z.T@z)/251))
        np.fill_diagonal(d,0)
        upper = squareform(d,checks=False)
        h = persistence_groups(linkage(upper,'single'),len(d))
        future = returns[t+1:t+21,good]-a-np.outer(spy[t+1:t+21],b)
        period = 'before 2024' if dates[t+1]<'2024' else 'from 2024'
        row = dict(universe=u,start=dates[t+1],period=period)
        if not corrected:
            cuts = cut_tree(linkage(upper,'average'),n_clusters=list(range(20,len(d))))
            grouped = np.array([np.sum(np.bincount(c)[c]>=2) for c in cuts.T])
            q = cuts[:,np.argmin(abs(grouped-(h>=0).sum()))]
            tda,plain = [cor(future,mean_other(future,l)) for l in (h,q)]
            ok = np.isfinite(tda+plain)
            row.update(TDA=tda[ok].mean(),matched=plain[ok].mean(),gap=(tda-plain)[ok].mean())
            common_57 = ok.copy()
        y = future/std
        peer = mean_other(y,h)
        local = np.full_like(peer,np.nan)
        for i in np.where(h>=0)[0]:
            d[i,i] = np.inf
            take = np.argsort(d[i])[:10]
            assert i not in take
            # Direct augmented regression on the observations, no Gram matrix solve.
            X = np.vstack((z[:,take],np.eye(10)*np.sqrt(.25*251)))
            w = nnls(X,np.r_[z[:,i],np.zeros(10)])[0]
            local[:,i] = y[:,take] @ (w/w.sum() if w.sum() else np.full(10,.1))
        hc,lc = cor(y,peer),cor(y,local)
        ok = np.isfinite(hc+lc)
        if not corrected:
            assert np.all(ok[common_57])
            ok = common_57
        row.update(common=int(ok.sum()),H0_z_corr=hc[ok].mean(),local_corr=lc[ok].mean(),
                   H0_z_mse=np.mean((y[:,ok]-peer[:,ok])**2),local_mse=np.mean((y[:,ok]-local[:,ok])**2))
        yield row


def main():
    out = []
    old = pd.read_csv(RES/'s58_astra_audit/windows.csv',dtype={'universe':str})
    for u in ['200','rest']:
        a = pd.DataFrame(independent(u,False))
        b = pd.DataFrame(independent(u,True))
        prev = old[old.universe==u].set_index('start')
        checks = json.loads((RES/f's57_more_stocks_research/report_{u}.json').read_text())['A_peer_quality']
        for period,x in a.groupby('period'):
            ref = checks[period]
            y = b[b.period==period].set_index('start')
            fields = ['common','H0_z_corr','local_corr','H0_z_mse','local_mse']
            assert len(x)==len(y)==ref['windows']
            delta = np.abs(y[fields]-prev.loc[y.index,fields]).max().max()
            out.append(dict(universe=u,period=period,windows=len(x),TDA=x.TDA.mean(),matched=x.matched.mean(),
                  s57_error=max(abs(x.TDA.mean()-ref['TDA']),abs(x.matched.mean()-ref['matched'])),
                  same_sample_scaled_H0=x.H0_z_corr.mean(),same_sample_local=x.local_corr.mean(),
                  same_sample_mse_reduction=1-x.local_mse.mean()/x.H0_z_mse.mean(),
                  s58_max_error=delta,H0_z=y.H0_z_corr.mean(),local=y.local_corr.mean(),
                  mse_reduction=1-y.local_mse.mean()/y.H0_z_mse.mean()))
        print(pd.DataFrame(out).to_string(index=False))
    result = pd.DataFrame(out)
    result.to_csv(RES/'s59_slide_check/peer_reference.csv',index=False)
    assert result.s57_error.max()<1e-8 and result.s58_max_error.max()<1e-8


if __name__=='__main__':
    main()
