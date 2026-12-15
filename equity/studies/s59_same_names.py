"""Condition on the exact H0 stock screen and compare alternative first-half hedges."""
from s59_slide_check import (np, pd, OUT, data, evaluate, factors, clusters, late_day, replace, morning_bars,
                             sizing, moments, vwap_350_400, calendar_proxy)


def regroup(distance,k):
    """Cut average linkage at k, absorb singletons, then recover as many splits as feasible."""
    n = len(distance)
    z = clusters.tree(distance,'average')
    active = set(range(n))
    leaves = {i:[i] for i in active}
    for i, (a,b) in enumerate(z[:n-k,:2].astype(int)):
        active.remove(a)
        active.remove(b)
        active.add(n+i)
        leaves[n+i] = leaves[a]+leaves[b]
    singles = sorted(i for i in active if i<n)
    keep = sorted(active.difference(singles))
    # Allocate singletons to their closest nonsingleton cluster by mean distance.
    # Retain their original attachment when recovering extra splits.
    if singles:
        group_mean = np.zeros((n,len(keep)))
        for i,parent in enumerate(keep):
            group_mean[leaves[parent],i] = 1/len(leaves[parent])
        for s,j in zip(singles,np.argmin(distance[singles] @ group_mean,axis=1)):
            parent = keep[j]
            while parent>=n:
                leaves[parent].append(s)
                a,b = z[parent-n,:2].astype(int)
                parent = min([a,b],key=lambda x:distance[s,leaves[x]].mean())
    groups = set(keep)
    while len(groups)<k:
        split = max((u for u in groups if u>=n and min(z[u-n,:2])>=n),default=-1)
        if split==-1:
            break
        groups.remove(split)
        groups.update(z[split-n,:2].astype(int))
    result = np.full(n,-1,int)
    for i,node in enumerate(sorted(groups)):
        result[leaves[node]] = i
    assert result.min()==0 and np.bincount(result).min()>=2
    return result,len(singles),k-len(groups)


def main():
    ctx = late_day.load()
    p = ctx.panel
    ix = ctx.dates[ctx.dates<data.FIRST_UNSEEN]
    days = ctx.days[:len(ix)]
    c = replace(ctx, days=days,dates=ix)
    truth = pd.read_csv(OUT/'daily.csv',header=[0,1],index_col=0,parse_dates=True).loc[ix]
    near = late_day.nearest_peer_weight(c)
    vol = late_day.late_volume_weight(c)
    skip = late_day.earnings_nights(c)[0]
    yesterday = np.roll(skip | data.corporate_actions(p),1,axis=0)
    proxy = calendar_proxy(p.dates,skip,1)
    fast,nxt = late_day.official_outcomes(c)
    worked = p.close_raw/vwap_350_400(c)*(1+nxt)-1
    m = morning_bars(c)
    sig = np.log(m['p1000']*(p.close_adj/p.close_raw)/np.roll(p.close_adj,1,axis=0))
    day = c.intraday['price_10']/m['v1000']-1
    ret,info = {},[]
    for arm,signal,omit,outcome,w,form in [('day',sig,yesterday,day,np.ones_like(vol),'rank_ties'),
            ('night',c.signal,skip,c.outcome,vol,'rank'), ('prior',c.signal,proxy,c.outcome,vol,'rank')]:
        print(arm)
        base = replace(c,outcome=outcome)
        pc = late_day.holdings(base,'PCA',signal=signal,exclude=omit,weight=w,form=form)
        groups = np.full_like(c.group,-2)
        mask = np.zeros_like(omit)
        for t in days:
            g = c.group[t]
            valid = (g>=0) & np.isfinite(signal[t]) & np.isfinite(c.sigma[t]) & np.isfinite(outcome[t]) & ~omit[t]
            ids,sizes = np.unique(g[valid],return_counts=True)
            take = valid & np.isin(g,ids[sizes>1])
            if take.sum()<30:
                continue
            mask[t] = take
            distance = factors.geometry(p.returns[t-252:t,take],p.market[t-252:t]).distance
            k = int((sizes>1).sum())
            labels,n,short = regroup(distance,k)
            groups[t,take] = labels
            a = clusters.same_group(g[take])
            b = clusters.same_group(labels)
            info.append(dict(arm=arm,date=p.dates[t],stocks=int(take.sum()),H0_groups=k,unmatched=short,
                       singles=n,shared_pairs=int((a&b).sum()//2),H0_pairs=int(a.sum()//2),average_pairs=int(b.sum()//2)))
        for name,group,kind,k in [('H0',c.group,'TDA',15),('average',groups,'TDA',15),
                                  ('market',c.group,'PCA',0),('PCA',c.group,'PCA',15)]:
            h = late_day.holdings(replace(base,group=group),kind,k,signal=signal,exclude=~mask,weight=w*near,form=form)
            assert np.all(h[~mask]==0)
            both = late_day.blend(h,pc)
            legs = {'night':{'fast':fast,'worked':worked},'day':{'day':day},'prior':{'proxy':worked}}[arm]
            for leg,o in legs.items():
                r = pd.Series(np.nansum(both[days]*o[days],axis=1),index=ix)
                if name=='H0':
                    np.testing.assert_allclose(r,truth['H0+PCA',leg],atol=1e-12,rtol=0)
                ret[name,leg] = r
    for name in ('H0','average','market','PCA'):
        for leg in ('fast','worked','proxy'):
            n = ret[name,leg]
            d = ret[name,'day']
            ret[name,leg+'_day'] = n+sizing(n,d)*d
    rows = []
    for (name,leg),r in ret.items():
        change,lo,hi = evaluate.sharpe_difference_ci(ret['H0',leg],r,60,2000,0)
        rows.append(dict(method=name,leg=leg,**moments(r),H0_gap=change,low=lo,high=hi))
    df = pd.DataFrame(info)
    df.to_csv(OUT/'same_names_groups.csv',index=False)
    pd.DataFrame(ret).to_csv(OUT/'same_names_daily.csv')
    scores = pd.DataFrame(rows)
    scores.to_csv(OUT/'same_names.csv',index=False)
    print(df.groupby('arm').unmatched.agg(['mean','max','sum']))
    print(scores[scores.leg.str.endswith('_day')].round(3).to_string(index=False))


if __name__=='__main__':
    main()
