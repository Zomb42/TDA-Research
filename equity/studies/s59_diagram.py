"""Make the slide 8 distinction between ring count and lifetime visible."""
from s59_geometry import vintage, topology, factors, plt, np, pd, OUT


def main():
    v = vintage('12-02')
    geo = factors.geometry(v.p.returns[v.t-252:v.t],v.p.market[v.t-252:v.t])
    h0,h1 = topology.diagrams(geo.distance)
    d = pd.read_csv(OUT/'slide8.csv')
    longest = int(np.argmax(h1[:,1]-h1[:,0]))
    b,y = h1[longest]
    assert abs((y-b)-d.iloc[0].h1_max_life)<1e-7
    ink,muted,teal,orange = '#162F43','#4A6070','#00776B','#BC4B10'
    fig,(left,right) = plt.subplots(1,2,figsize=(12.3,5.45),gridspec_kw={'width_ratios':[1,1.1]})
    fig.text(.063,.92,'The longest loop stands out, even with fewer loops overall',fontsize=18,weight='bold',color=ink)
    fig.text(.063,.85,'November 9, 2026   /   200 stocks   /   SPY removed over the preceding 252 sessions',fontsize=11.5,color=muted)
    left.plot([1,1.47],[1,1.47],lw=1,c='#9EB0B8')
    left.scatter(h1[:,0],h1[:,1],s=18,c=teal,alpha=.62,edgecolors='none')
    left.plot([b,b],[b,y],lw=2,c=orange)
    left.scatter([b],[y],s=40,c=orange)
    left.annotate('Longest loop\n1.144 to 1.267',xy=(b,y),xytext=(1.025,1.344),fontsize=10.5,
                  color=orange,arrowprops={'arrowstyle':'-','color':orange})
    left.set_title('All 108 H1 loops',weight='bold',loc='left',pad=13,color=ink)
    left.set_xlabel('Birth distance')
    left.set_ylabel('Death distance')
    for i,(key,color) in enumerate([('sector','#397BA4'),('scrambled',teal)]):
        values = d.loc[d.model==key,'h1_max_life']
        right.scatter(values,i+np.random.default_rng(i).uniform(-.16,.16,len(values)),s=15,c=color,alpha=.55,edgecolors='none')
    right.axvline(y-b,c=orange,lw=1.7)
    right.text(y-b-.002,1.39,'Observed  0.123',ha='right',weight='bold',fontsize=10.5,color=orange)
    right.set_xlim(.05,.13)
    right.set_ylim(-.48,1.61)
    right.set_yticks([0,1],['SPY and sector\nfit retained','SPY fit\nretained'])
    right.set_title('Longest loop in each of 99 shuffles per model',weight='bold',loc='left',pad=13,color=ink)
    right.set_xlabel('Death distance minus birth distance')
    for ax in [left,right]:
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.tick_params(length=0,labelsize=10,pad=6,colors=muted)
        ax.set_facecolor('#F3F6F8')
        ax.grid(color='white',lw=1.2)
    fig.subplots_adjust(left=.087,right=.96,top=.72,bottom=.19,wspace=.41)
    fig.text(.063,.035,'Each dot on the right represents a whole diagram. Persistence measures the range of distance thresholds that support a loop.',
             fontsize=10.4,color=muted)
    fig.savefig(OUT/'slide8_check.png',dpi=140)
    plt.close(fig)


if __name__=='__main__':
    main()
