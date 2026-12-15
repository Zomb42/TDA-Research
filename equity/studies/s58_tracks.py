"""Study 58. How often do the matched diagram points still name any of the same stocks?"""
import json
import numpy as np
import pandas as pd
from s58_geometry import CACHE, OUT, REF, VINTAGES, data
from s54_ring_birth_and_closing import match_diagrams


def shared(x, y):
    return ((x[:, :, None] == y[:, None, :]) & (x[:, :, None] >= 0)).any(axis=(1, 2))


def run(name):
    v = VINTAGES[name]
    p = data.load_panel(v)
    tab = np.load(CACHE/f'ring_links_{v}.npz')['bars']
    rings = json.loads(str(np.load(CACHE/f'rings_{v}.npz')['rings']))
    first = p.dates.searchsorted(data.FIRST_UNSEEN)
    starts = np.r_[0, np.where(np.diff(tab[:, 0]))[0]+1, len(tab)]
    n = len(tab)
    track = np.arange(n)
    segment = track.copy()
    selected = np.zeros(n, bool)
    transitions = []
    rng = np.random.default_rng(58)
    for i, (a, b) in enumerate(zip(starts, starts[1:])):
        t = int(tab[a, 0])
        bars = rings[str(p.dates[t].date())]
        if bars:
            m = tab[a:b, 2].astype('f4') - tab[a:b, 1].astype('f4')
            selected[a:b] = m.astype(float) > bars[0][2]
        if i == 0:
            continue
        last = starts[i-1]
        matches = match_diagrams(tab[last:a, 1:3], tab[a:b, 1:3])
        src = np.fromiter(matches.keys(), int) + last
        dst = np.fromiter(matches.values(), int) + a
        track[dst] = track[src]
        x, y = tab[src, 3:], tab[dst, 3:]
        agree = shared(x, y)
        segment[dst[agree]] = segment[src[agree]]
        if t < first:
            control = shared(x, rng.permutation(y))
            for sig in (True, False):
                use = selected[src] == sig
                transitions.append([sig, use.sum(), agree[use].sum(), control[use].sum()])
    f = pd.DataFrame(dict(day=tab[:, 0].astype(int), track=track, segment=segment, selected=selected))
    hist = f[f.day < first]
    chosen = hist[hist.selected].drop_duplicates('track')
    selected_tracks = chosen.track
    full = f.groupby('track').size().loc[selected_tracks]
    ref = json.loads((REF/f'report_{name}.json').read_text())['B_ring_formation']['B_process']
    assert len(full) == ref['vines_significant_at_least_once']
    assert full.median() == ref['days_in_full_diagram_median']
    dur = hist.groupby('track').size().loc[selected_tracks]
    segments = hist.groupby('segment').size()
    anchored = segments.loc[chosen.segment]
    all_selected = segments.loc[hist[hist.selected].segment.unique()]
    significant = hist.groupby('track').selected.sum().loc[selected_tracks]
    sig_days = hist.groupby('segment').selected.sum().loc[all_selected.index]
    counts = pd.DataFrame(transitions, columns=['selected', 'n', 'shared', 'random']).groupby('selected').sum()
    pct = counts.div(counts.n, axis=0)
    return dict(universe=name, tracks=len(full), published_median=full.median(), historical_median=dur.median(),
                median_selected_days=significant.median(), anchored_median=anchored.median(),
                selected_segments=len(all_selected), segment_median=all_selected.median(),
                segment_selected_median=sig_days.median(), intact_share=np.mean(dur.values == anchored.values),
                share_named_from_selected=pct.at[True, 'shared'], chance_selected=pct.at[True, 'random'],
                share_named_from_other=pct.at[False, 'shared'], chance_other=pct.at[False, 'random'])


if __name__ == '__main__':
    rows = []
    for name in ['200','rest']:
        rows.append(run(name))
        print(rows[-1])
        pd.DataFrame(rows).to_csv(OUT/'tracks.csv', index=False)
