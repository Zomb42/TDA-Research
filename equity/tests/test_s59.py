"""Reconcile study 59 tables from the saved returns. Run after regenerating the study."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'studies'))
from s59_slide_check import OUT, np, pd, json, data, evaluate
from s59_same_names import regroup


def read(name):
    return pd.read_csv(OUT/name,index_col=0,header=[0,1],parse_dates=True)


def sh(x):
    return np.sqrt(252)*np.mean(x)/np.std(x,ddof=1)


def test_reconcile():
    r = read('daily.csv')
    cuts = {'history':r.index<data.FIRST_UNSEEN,'before_2024':r.index<data.SPLIT,
            'from_2024':(r.index>=data.SPLIT)&(r.index<data.FIRST_UNSEEN),'including_extension':np.ones(len(r),bool)}
    assert len(r)==2473 and cuts['history'].sum()==2456
    for row in pd.read_csv(OUT/'performance.csv').itertuples():
        x = r[row.method][row.leg].values[cuts[row.period]]
        assert len(x)==row.n
        np.testing.assert_allclose([sh(x),x.mean()*1e4,x.std(ddof=1)*1e4],
                                   [row.sharpe,row.mean_bp,row.sd_bp],atol=1e-9,rtol=0)
    for name,perf in [('day_recheck_daily.csv','day_recheck.csv'),('same_names_daily.csv','same_names.csv')]:
        part = read(name)
        assert part.index.equals(r.index[cuts['history']])
        for row in pd.read_csv(OUT/perf).itertuples():
            np.testing.assert_allclose(sh(part[row.method][row.leg].values),row.sharpe,atol=1e-9,rtol=0)
    for name in r.columns.levels[0]:
        for leg in ['fast','worked','proxy']:
            night,day = r[name][leg].values,r[name]['day'].values
            total = r[name][leg+'_day'].values
            for i in [0,59,60,125,126,127,2455,2472]:
                w = 1. if i<60 else np.clip(np.std(night[max(i-126,0):i])/np.std(day[max(i-126,0):i]),.25,4.)
                assert abs(total[i]-night[i]-w*day[i])<1e-13
    np.testing.assert_allclose([sh(r['H0+PCA'][k].values[cuts['history']]) for k in ['fast_day','worked_day','proxy']],
                               [5.30969204574,5.19232837277,4.14958627351],atol=1e-9,rtol=0)


def test_geometry():
    checks = pd.read_csv(OUT/'group_check.csv')
    assert len(checks)==2473 and checks.iloc[:,1:5].abs().max().max()<1e-9
    assert pd.read_csv(OUT/'chart_values.csv').match.all()
    a = pd.read_csv(OUT/'slide5.csv')
    assert a.loc[a.fit=='same window','end_pct'].abs().max()<1e-9
    assert a.loc[a.fit=='past only','end_pct'].abs().min()>1
    b = pd.read_csv(OUT/'slide8.csv')
    assert (b.groupby('model').size().sort_values().values==[1,1,99,99]).all()
    assert b.iloc[0].h0_below_1==125 and b.iloc[0].h1_count==108
    for model in ('sector','scrambled'):
        assert b.loc[b.model==model,'h1_max_life'].max()<b.iloc[0].h1_max_life
    tree = json.loads((OUT/'geometry.json').read_text())['tree']
    assert tree['pictured']==30 and tree['changed']==388


def test_same_eligibility():
    rng = np.random.default_rng(7)
    for n,k in [(30,1),(30,5),(100,40),(175,70)]:
        distance = np.sqrt(np.maximum(0,2*(1-np.corrcoef(rng.standard_normal((n,252))))))
        labels,_,short = regroup(distance,k)
        assert (np.bincount(labels)>=2).all() and len(np.unique(labels))==k-short
    a = read('same_names_daily.csv')
    r = read('daily.csv').loc[a.index]
    for leg in a['H0']:
        np.testing.assert_allclose(a['H0'][leg],r['H0+PCA'][leg],atol=1e-12,rtol=0)


def split_table():
    a = read('same_names_daily.csv')
    rows=[]
    for leg in a['H0']:
        for name,mask in [('before_2024',a.index<data.SPLIT),('from_2024',a.index>=data.SPLIT)]:
            x,y = a['H0'][leg].values[mask], a['average'][leg].values[mask]
            diff,lo,hi = evaluate.sharpe_difference_ci(x,y,block=60,repetitions=2000,seed=0)
            rows.append(dict(period=name,leg=leg,H0=sh(x),average=sh(y),gap=diff,low=lo,high=hi))
    pd.DataFrame(rows).to_csv(OUT/'same_names_periods.csv',index=False)


if __name__=='__main__':
    for test in (test_reconcile,test_geometry,test_same_eligibility):
        test()
        print('Passed',test.__name__)
    split_table()
