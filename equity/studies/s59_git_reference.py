"""Compare with the pre-audit commit, using standard-library math only. Read-only for existing sources."""
import csv
import io
import json
import math
from pathlib import Path
import statistics as stats
import subprocess

REV = '06843674521ab7721fab8485e6d9eef7e3266c94'
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'equity/results/s59_slide_check'
REF = 'equity/results/s52_headline_late_volume/'
files = {}


def reference(path):
    x = subprocess.check_output(['git','show',REV+':'+path],cwd=ROOT)
    files[path] = x == (ROOT/path).read_bytes()
    assert files[path], path
    return x


def original(folder):
    x = reference('equity/results/'+folder+'/daily_returns.csv')
    rows = list(csv.DictReader(io.StringIO(x.decode())))
    d = {r['date']:r for r in rows if r['date']<='2026-11-09'}
    assert len(d)==2456
    return d


def local(path, head):
    with path.open() as f:
        r = csv.reader(f)
        headers = [next(r) for _ in range(head)]
        d = {row[0]:row for row in r if row[0]<='2026-11-09'}
    keys = list(zip(*headers[:2]))
    return lambda a,b:[float(d[t][keys.index((a,b))]) for t in dates]


def sharpe(x):
    return math.sqrt(252)*stats.fmean(x)/stats.stdev(x)


def combine(n,d):
    out = []
    for i, (x,y) in enumerate(zip(n,d)):
        prev = slice(max(0,i-126),i)
        scale = stats.stdev(n[prev])/stats.stdev(d[prev]) if i>=60 else 1
        out.append(x+max(.25,min(4,scale))*y)
    return out


if __name__=='__main__':
    reference('presentation/TDA_equity_talk.pptx')
    ref = json.loads(reference(REF+'report.json'))
    book = json.loads(reference(REF+'day_and_night.json'))
    r52 = original('s52_headline_late_volume')
    r49 = original('s49_late_volume_weight')
    r36 = original('s36_day_night_pieces')
    r26 = original('s26_recommended')
    r30 = original('s30_merge_and_cut')
    dates = sorted(r52)
    assert all(sorted(r)==dates for r in (r49,r36,r26,r30))
    col = lambda table,k:[float(table[t][k]) for t in dates]
    fast = col(r52,'3:50 signal / 3:50 fill')
    worked = col(r52,'3:50 signal / 3:50-4:00 average fill')
    day = col(r36,'day signal whole move (study 35) | TDA + PCA')
    r58 = local(OUT.parent/'s58_astra_audit/daily_bps.csv',3)
    r59 = local(OUT/'daily.csv',2)
    rows = {}
    def check(key,x,saved):
        rebuilt = sharpe(x)
        assert abs(rebuilt-saved) < 1e-8, (key,rebuilt,saved)
        rows[key] = {'computed':rebuilt,'reference':saved,'abs_error':abs(rebuilt-saved)}
    def same(a,b):
        return max(abs(x-y) for x,y in zip(a,b,strict=True))
    check('s26_deck',col(r26,'3:50 signal / 3:50 fill'),sharpe(col(r30,'fast (3:50 / 3:50) | single + persistence (TDA) | blend 50%')))
    for key in ['PCA 15 alone','single + persistence (TDA) | half','single + fixed cut (matched) | half']:
        rows[key] = {'computed':sharpe(col(r30,'fast (3:50 / 3:50) | '+key))}
    for label,x in [('fast',fast),('worked',worked)]:
        check(label,x,ref['earnings_calendars']['SEC filing times (known afterwards)'][label])
        check(label+'_day',combine(x,day),book['night '+label+' + day']['sharpe'])
    check('s49_combined_direct',col(r49,'weighted night + day'),book['night fast + day']['sharpe'])
    pca = col(r49,'weighted night + day, PCA only')
    check('s49_PCA_direct',pca,sharpe(r59('PCA','fast_day')))
    for leg,key in [('gross','worked'),('effective','worked_after_effective_spread')]:
        prior = ref['earnings_calendars']["last year's night +/- 1 trading days"][key]
        check('s58_proxy_'+leg,r58('prior',leg),prior)
    check('s59_proxy',r59('H0+PCA','proxy'),ref['earnings_calendars']["last year's night +/- 1 trading days"]['worked'])
    daily_errors = {'s49_vs_s36_s52':same(col(r49,'weighted night + day'),combine(fast,day)),
                    's49_vs_s59':same(col(r49,'weighted night + day'),r59('H0+PCA','fast_day')),
                    's49_PCA_vs_s59':same(pca,r59('PCA','fast_day')),
                    's52_vs_s58':same(worked,[x/10000 for x in r58('filings','gross')])}
    assert max(daily_errors.values()) < 1e-11
    result = dict(commit=REV,identical_to_commit=files,dates=[dates[0],dates[-1]],n=len(dates),
                  sharpe=rows,max_daily_return_errors=daily_errors)
    print(json.dumps(result,indent=2))
    (OUT/'git_reference.json').write_text(json.dumps(result,indent=2)+'\n')
