import json,os,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.ndimage import median_filter,uniform_filter1d
H=os.path.expanduser('~/w/');r=json.load(open(H+'fold2.json'));plt.rcParams['font.family']='Inter'
BG,T1,T2,GR='#191919','#efefef','#9c9c9c','#333333';C=dict(game='#b8b8b8');C['06']='#e76624';C['07']='#338ced';N=dict(game='Game mesh');N['06']='Experiment 6';N['07']='Experiment 7'
f,ax=plt.subplots(2,1,figsize=(16,10.4),facecolor=BG,gridspec_kw=dict(height_ratios=[1.45,1],hspace=.45,left=.055,right=.89,top=.80,bottom=.075))
def sm(v,n=15): v=np.array(v,float);i=np.arange(len(v));ok=np.isfinite(v);v=np.interp(i,i[ok],v[ok]);return uniform_filter1d(median_filter(v,n,mode='nearest'),n,mode='nearest')
for a,k,t,lab in((ax[0],'body','Body line: nose corner, front fender, door, rear haunch, tail',0),(ax[1],'valley','Crease in the bonnet beside the fender: vent to windscreen',0)):
    x=np.array(r[k]['y'])+2175;a.set_facecolor(BG)
    s=slice(12,None) if k=='valley' else slice(None)        # the first 120 mm of the crease run through the vent corner
    e={n:sm(r[k][n])[s] for n in('game','06','07')};X=x[s]
    for n in('game','06','07'): a.plot(X,e[n],c=C[n],lw=2,solid_capstyle='round',ls='-',zorder=4 if n=='07' else 3,label=N[n])
    v=sorted(e,key=lambda n:e[n][-1]);y=[e[n][-1] for n in v];gap=np.ptp(a.get_ylim())*(.075 if k=='body' else .12)
    for i in(1,2): y[i]=max(y[i],y[i-1]+gap)
    for n,q in (zip(v,y) if k=='valley' else ()): a.annotate(N[n],(X[-1],e[n][-1]),(X[-1]+(35 if k=='body' else 9),q),color=T1,fontsize=13,va='center',annotation_clip=False)
    a.set_title(t,loc='left',color=T1,fontsize=16,fontweight='semibold',pad=12);a.set_ylim(0,80 if k=='body' else 20);a.set_yticks(range(0,81,20) if k=='body' else range(0,21,5));a.set_xlim(X[0],X[-1]);a.grid(axis='y',c=GR,lw=1);a.tick_params(colors=T2,labelsize=12,length=0);a.yaxis.set_major_formatter(lambda v,_:f'{v:.0f}°');a.xaxis.set_major_formatter(lambda v,_:f'{v:,.0f}');[z.set_visible(False) for z in a.spines.values()]
    print(k,{n:(e[n].mean().round(1)) for n in e})
    for n in('06','07'):
        d=e[n]/e['game']; i=d.argmin();print(n,'worst ratio',d[i].round(2),'at',X[i],e[n][i].round(1),e['game'][i].round(1))
for y0,y1,t in((-1611+2175,-811+2175,'front wheel arch'),(-450+2175,625+2175,'door'),(918+2175,1711+2175,'rear wheel arch')):
    ax[0].plot([y0,y1],[2,2],c='#5c5c5c',lw=3,solid_capstyle='butt');ax[0].text((y0+y1)/2,4,t,color=T2,fontsize=12,ha='center')
ax[1].set_xlabel('mm behind the nose tip',color=T2,fontsize=12,loc='left')
h,l=ax[0].get_legend_handles_labels();f.legend(h,l,loc='upper left',bbox_to_anchor=(.047,.912),ncol=3,frameon=False,labelcolor=T1,fontsize=13)
f.text(.055,.955,'How sharply the lines fold, compared with the game mesh',color=T1,fontsize=23,fontweight='bold')
f.text(.055,.925,'Angle between the surface 25 mm to one side of the line and 25 mm to the other, averaged over about 150 mm. Higher means a crisper line.',color=T2,fontsize=13.5)
f.savefig(H+'out/fold_chart.png',dpi=120,facecolor=BG)
