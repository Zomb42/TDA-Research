"""Verify the three embedded geometry pictures, then stress-test the pictures' interpretations."""
from types import SimpleNamespace
from zipfile import ZipFile
from scipy.cluster.hierarchy import cophenet, dendrogram
from scipy.spatial.distance import squareform
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from s59_slide_check import (np, pd, data, factors, clusters, ROOT, RES, OUT, json)
from tdaeq import topology

DECK = ROOT.parent/'presentation'
REF = json.loads((DECK/'figures/data_story.json').read_text())
TRIOS = {'Oil refiners':['MPC','PSX','VLO'], 'Big banks':['JPM','BAC','WFC'],
         'Chip equipment':['AMAT','KLAC','LRCX'], 'One from each group':['MPC','JPM','AMAT']}


def vintage(day):
    name = 'equity_daily_expanded_2016_2026-'+day
    p = data.load_panel(name)
    t = p.dates.get_loc(REF['persistence_date'])
    g = np.load(RES/'_cache'/f'late_day_{name}.npz')['group'][t]
    return SimpleNamespace(p=p,t=t,g=g,name=name)


def lines(v):
    p,t,g = v.p,v.t,v.g
    h, m = p.returns[t-252:t],p.market[t-252:t]
    rows = []
    fig, axes = plt.subplots(2,4,figsize=(14,6.6), sharex=True, sharey=True)
    for j,(label,trio) in enumerate(TRIOS.items()):
        cols = [p.symbols.index(a) for a in trio]
        original = factors.geometry(h[:,cols],m).residual
        rolling = []
        for k in range(t-252,t):
            _,a,b = factors.remove_market(p.returns[k-252:k,cols],p.market[k-252:k])
            rolling.append(p.returns[k,cols]-a-b*p.market[k])
        for r,y in enumerate([original,np.array(rolling)]):
            corr = np.corrcoef(y.T)[np.triu_indices(3,1)].mean()
            if r==0:
                np.testing.assert_allclose(corr,REF['intuition']['group_corr'][label],atol=1e-10,rtol=0)
            ax = axes[r,j]
            ax.axhline(0,lw=.7,color='#9DABB8')
            sums = np.cumsum(y,axis=0)*100
            for a,(ticker,color) in enumerate(zip(trio,['#006BB0','#B54708','#00816D'])):
                ax.plot(sums[:,a],color=color,lw=1.25,label=ticker)
                rows.append(dict(panel=label,fit=['same window','past only'][r],ticker=ticker,
                    label=int(g[cols[a]]),corr=corr,end_pct=sums[-1,a]))
            if r==0:
                ax.legend(frameon=False,ncol=3,fontsize=8.5,loc='upper left',columnspacing=.7,handlelength=1.1)
                ax.set_title(label,fontsize=13,fontweight='bold',loc='left',pad=10)
            ax.set_xticks([0,251],[p.dates[t-252].strftime('%b %Y'),p.dates[t-1].strftime('%b %Y')])
            ax.get_xticklabels()[0].set_ha('left') if r else None
            ax.get_xticklabels()[-1].set_ha('right') if r else None
            ax.set_ylim(-85,100)
            ax.text(.03,.025,f'Mean correlation  {corr if abs(corr)>.005 else 0.:.2f}',transform=ax.transAxes,fontsize=10,
                    bbox=dict(facecolor='white',edgecolor='none',alpha=.87))
            ax.tick_params(length=0,labelsize=9,pad=5,colors='#485968')
            ax.spines[:].set_visible(False)
            ax.set_facecolor('#F2F6F9')
    axes[0,0].set_ylabel('Fit over the year shown',fontsize=11,labelpad=10)
    axes[1,0].set_ylabel('Fit before each day',fontsize=11,labelpad=10)
    fig.text(.06,.94,'The stocks still move together when the endpoints are free',fontsize=19,weight='bold',color='#162835')
    fig.text(.06,.89,'Cumulative log returns after removing SPY, in percentage points. Each lower-panel fit uses the prior 252 sessions.',fontsize=12,color='#485968')
    fig.subplots_adjust(left=.075,right=.965,top=.805,bottom=.085,wspace=.075,hspace=.1)
    fig.savefig(OUT/'slide5_check.png',dpi=140)
    plt.close(fig)
    df = pd.DataFrame(rows)
    df.to_csv(OUT/'slide5.csv',index=False)
    print(df.round(3).to_string(index=False))


def draw_trees(distance, full, names, labels):
    fig, axes = plt.subplots(2,1,figsize=(13,7.5))
    fig.text(.067,.94,'The same 30 stocks merge earlier through the other 170',weight='bold',fontsize=18,color='#122C40')
    fig.text(.067,.893,'Teal branches join stocks from one selected group. Gray branches span groups or include an unassigned stock.',color='#42586A',fontsize=11)
    for ax, matrix, caption in zip(axes,[distance,full],
            ['Slide 7   /   Tree rebuilt on the pictured stocks','All 200 stocks   /   Hidden stocks retained as links']):
        z = clusters.tree(matrix,'single')
        # Re-clustering the full-tree cophenetic distances preserves their heights exactly.
        if matrix is full:
            np.testing.assert_allclose(squareform(cophenet(z)),full,atol=1e-9)
        members = {i:{int(l)} for i,l in enumerate(labels)}
        for i, (a,b,*_) in enumerate(z):
            members[len(names)+i]=members[int(a)] | members[int(b)]
        def color(k):
            return '#008475' if len(members[k])==1 and min(members[k])>=0 else '#97A7B6'
        dendrogram(z,labels=names.tolist(),ax=ax,leaf_rotation=40,leaf_font_size=9,link_color_func=color)
        for line in ax.collections:
            line.set_linewidth(2)
        ax.set_title(caption,fontsize=12,loc='left',fontweight='bold',pad=8,color='#203947')
        ax.spines[:].set_visible(False)
        ax.set_yticks([0,.3,.6,.9,1.2])
        ax.set_ylim(0,1.4)
        ax.set_ylabel('Merge distance',fontsize=10)
        ax.set_axisbelow(True)
        ax.grid(False)
        ax.grid(axis='y',color='#E2EBF2',lw=.7)
        ax.tick_params(length=0,colors='#3E5665')
    fig.subplots_adjust(top=.81,left=.08,right=.98,bottom=.10,hspace=.62)
    fig.savefig(OUT/'slide7_check.png',dpi=140)
    plt.close(fig)


def tree(v):
    p,t,g = v.p,v.t,v.g
    pool = 'MA V MPC PSX VLO COP CVX XOM EOG JPM BAC C WFC GS MS AMAT KLAC LRCX HD LOW KO PG CL AEP DUK SO AAPL MSFT TSLA LLY NFLX'.split()
    idx = [p.symbols.index(s) for s in pool if s in p.symbols and g[p.symbols.index(s)]!=-2]
    idx = [i for i in idx if g[i]<0 or np.count_nonzero(g[idx]==g[i])>1]
    geo = factors.geometry(p.returns[t-252:t],p.market[t-252:t])
    full = squareform(cophenet(clusters.tree(geo.distance,'single')))[np.ix_(idx,idx)]
    shown = squareform(cophenet(clusters.tree(geo.distance[np.ix_(idx,idx)],'single')))
    draw_trees(geo.distance[np.ix_(idx,idx)], full, np.array(p.symbols)[idx], g[idx])
    delta = shown-full
    a,b = np.unravel_index(np.argmax(delta),delta.shape)
    cut = np.load(RES/'_cache'/f'merge_and_cut_{v.name}.npz')['single_fixed'][t]
    sizes = lambda x: sorted(np.unique(x[x>=0],return_counts=True)[1].tolist(), reverse=True)
    saved = json.loads((DECK/'figures/data.json').read_text())['group_sizes']
    assert sizes(g)==saved['persistence'] and sizes(cut)==saved['one_cut']
    return dict(pictured=len(idx),pairs=len(idx)*(len(idx)-1)//2,changed=int((delta>1e-8).sum()//2),
        max_pair=[p.symbols[idx[a]],p.symbols[idx[b]]],largest_delta=delta[a,b],
        full=full[a,b],subset=shown[a,b],groups=len(sizes(g)),largest=sizes(g)[0],one_cut_largest=sizes(cut)[0],
        within=geo.corr[clusters.same_group(g)].mean(),one_cut_within=geo.corr[clusters.same_group(cut)].mean())


def diagram(z):
    h0,h1 = topology.diagrams(z.distance)
    arr = clusters.tree(z.distance,'single')[:,2]
    np.testing.assert_allclose(arr,np.sort(h0[:,1]),atol=1e-6,rtol=0)
    return dict(h0_median_death=float(np.median(h0[:,1])),h0_min_death=float(h0[:,1].min()),
        h0_below_1=int((h0[:,1]<1).sum()),h1_count=len(h1),h1_max_life=float(topology.lifetimes(h1).max(initial=0)))


def persistence(v):
    p,t = v.p,v.t
    h,m = p.returns[t-252:t],p.market[t-252:t]
    z = factors.geometry(h,m)
    assert np.isfinite(h).all()
    birth,death,first,last = topology.bars_with_links(z.distance)
    j = np.argmax(death-birth)
    assert min(*first[j],*last[j])>=0
    ring = dict(birth=float(birth[j]),death=float(death[j]),
                birth_link=np.array(p.symbols)[first[j]].tolist(),closing_link=np.array(p.symbols)[last[j]].tolist())
    (OUT/'longest.json').write_text(json.dumps(ring,indent=2)+'\n')
    out = [dict(model='real',run=0,**diagram(z)),
           dict(model='without_GOOG',run=0,**diagram(factors.geometry(np.delete(h,p.symbols.index('GOOG'),axis=1),m)))]
    for model in ['scrambled','sector']:
        rng = np.random.default_rng(0)
        for i in range(99):
            if model=='scrambled':
                x = topology.shuffle_each_stock(z.residual,rng)+m[:,None]*z.beta
            else:
                x = topology.market_and_groups(h,m,p.sectors,rng)
            out.append(dict(model=model,run=i,**diagram(factors.geometry(x,m))))
    table = pd.DataFrame(out)
    table.to_csv(OUT/'slide8.csv',index=False)
    for r in [out[0],out[2]]:
        for k,x in REF['persistence'][r['model']].items():
            np.testing.assert_allclose(r[k],x,atol=1e-7,rtol=0)
    print(table.groupby('model').median().to_string())
    return {k:dict(max=float(a.h1_max_life.max()),min=float(a.h1_max_life.min()),
             exceed=int((a.h1_max_life>=out[0]['h1_max_life']).sum()),
             early_max=int(a.h0_below_1.max())) for k,a in table.groupby('model')}


def main():
    OUT.mkdir(exist_ok=True)
    with ZipFile(DECK/'TDA_equity_talk.pptx') as deck:
        for n,f in enumerate(['group_lines','h0_tree','persistence'],3):
            assert deck.read(f'ppt/media/image{n}.png') == (DECK/f'figures/{f}.png').read_bytes()
    v = vintage('12-02')
    lines(v)
    result = dict(tree=tree(vintage('11-27')),persistence=persistence(v))
    print(result)
    (OUT/'geometry.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
