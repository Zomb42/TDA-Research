"""Generate the two audit figures from the saved study summaries."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from s58_geometry import OUT

ink, muted, line = '#182F41', '#4C6476', '#DCE4E9'
blue, green, orange = '#3265AA', '#007769', '#B45325'
plt.rcParams.update({'font.family':'DejaVu Sans', 'text.color':ink, 'axes.labelcolor':ink,
                     'xtick.color':muted, 'ytick.color':ink, 'font.size':10,
                     'axes.spines.top': False, 'axes.spines.right':False,
                     'axes.spines.bottom':False, 'axes.spines.left':False})


def base(title, subtitle, left):
    fig, ax = plt.subplots(figsize=(10.5,4.6))
    fig.subplots_adjust(top=.70, left=left, right=.95, bottom=.18)
    fig.text(.04,.91,title, fontsize=16, fontweight='bold')
    fig.text(.04,.837,subtitle,fontsize=10.5,color=muted)
    ax.tick_params(length=0, pad=9)
    return fig, ax


def peers():
    v = pd.read_csv(OUT/'peers.csv').pivot(index=['universe','period'],columns='metric',values='value')
    fig, ax = base('A separate peer mix for each stock tracks it more closely',
                   'Average correlation over the next 20 sessions on the same grouped stocks, after removing SPY.',.255)
    for row, (u,p) in enumerate([('200','before 2024'),('200','from 2024'),('rest','before 2024'),('rest','from 2024')]):
        x = v.loc[(u,p)]
        y = 3-row
        ax.plot([x['three_z_corr'],x['local_corr']], [y,y],color=line,lw=3,zorder=1)
        for k, color, label, glyph in [('three_z',muted,'Nearest three','s'),('H0_z',blue,'H0 group','o'),
                                        ('H0_fit',orange,'Fit within H0 group','D'),('local',green,'Fit among ten nearest','o')]:
            ax.scatter(x[k+'_corr'],y, color=color,s=65, zorder=3,marker=glyph, edgecolor='white',
                       label=label if row == 0 else None)
        for key, color, delta in [('H0_z',blue,-.27),('local',green,-.27)]:
            ax.text(x[key+'_corr'],y+delta,f"{x[key+'_corr']:.3f}",color=color,ha='center',va='center',fontsize=9)
    ax.set_xlim(.57,.685)
    ax.set_ylim(-.48,3.34)
    ax.set_yticks([3,2,1,0],['200   ·   Before 2024','200   ·   From 2024','303   ·   Before 2024','303   ·   From 2024'])
    ax.axhline(1.5,color=line,lw=.8)
    ax.grid(axis='x',color=line,alpha=.65)
    ax.set_axisbelow(True)
    fig.legend(loc='center left', bbox_to_anchor=(.031,.759), ncol=4,frameon=False,handletextpad=.35)
    fig.text(.04,.038,'All four methods scale returns by past volatility. The two stock sets share dates. The sample ends November 9, 2026.',fontsize=9,color=muted)
    fig.savefig(OUT/'peers.png',dpi=170)
    plt.close(fig)


def trading():
    v = pd.read_csv(OUT/'risk_annual.csv',header=[0,1,2],index_col=0)
    s = v['bps'].xs('effective_plus_01c',axis=1,level=1)
    fig, ax = base('Skipping weak signals helped in most years',
                   'Mean daily return in basis points after the effective spread, modeled fee and 0.1¢ per share each way.',.085)
    x = np.arange(len(s))
    for k, color, label, dx in [('prior',blue,'Original blend',-.19),('flat',green,'Common threshold',.19)]:
        ax.bar(x+dx, s[k],color=color,width=.335,label=label)
    ax.plot(x, s['flat_pca'], marker='D',markersize=5,color=orange,lw=0,label='Common threshold, PCA alone')
    ax.set_xticks(x,s.index.astype(str))
    ax.axhline(0,color=ink,lw=.85)
    ax.grid(axis='y',color=line,lw=.7)
    ax.set_axisbelow(True)
    fig.legend(loc='center left',bbox_to_anchor=(.03,.759),ncol=3,frameon=False,handletextpad=.6)
    fig.text(.04,.035,'Prior-year earnings calendar. Size uses trailing volatility, capped at 1× gross. Partial years in 2017 and 2026. No price impact or financing.',fontsize=8.9,color=muted)
    fig.savefig(OUT/'trading.png',dpi=170)
    plt.close(fig)


if __name__ == '__main__':
    peers()
    trading()
