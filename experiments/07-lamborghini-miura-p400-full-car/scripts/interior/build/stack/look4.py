from loc import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
S={'panel':(TX,'k'),'bez':('CenterStackStructure_a.blkplastic_mgl','C0'),'dialprint':('CenterStackStructure_label_a.gauge_001','C1'),'emb':('CenterStackStructure_a.plastic_embossed_002','C2'),'glass':('glassGaugeCenterStack_a.gls_clear','C9'),'steel':('CenterStackBezels_a.steel','r'),'chrome':('CenterStackBezels_a.chrome','r')}
for n in 'fuel hour minute oilPress oilTemp voltage water'.split():S[n]=(n+'_a.gauge_needle_002','m')
S['sec']=('second_a.gauge_needle_002_RED','r')
S={k:(load(f),c) for k,(f,c) in S.items()}
def cut(m,k,v0):
    V=L(m.vertices);T=trimesh.Trimesh(V,m.faces,process=False);n=np.eye(3)[k];s=trimesh.intersections.mesh_plane(T,n,n*v0);return s
f,ax=plt.subplots(2,3,figsize=(27,17))
def pl(a,k,v0,xl,yl):
    o=[1,2] if k==0 else [0,2]
    for nm,(m,c) in S.items():
        for s in cut(m,k,v0):a.plot(s[:,o[0]],s[:,o[1]],color=c,lw=1,marker='.',ms=3)
    a.set_xlim(xl);a.set_ylim(yl);a.set_aspect('equal');a.grid(alpha=.3);a.set_title(f'{"xvh"[k]}={v0}')
pl(ax[0,0],0,70.5,(330,425),(-36,6));pl(ax[0,1],0,-73.3,(245,340),(-36,6));pl(ax[0,2],0,70.5,(180,240),(-10,8))
pl(ax[1,0],1,377,(-122,-35),(-25,5));pl(ax[1,1],1,300,(30,122),(-30,5));pl(ax[1,2],0,30,(395,425),(-8,4))
f.tight_layout();f.savefig('cuts.png',dpi=70)
P=L(S['panel'][0].vertices)
def show(k,v0,o):
    T=cut(S['panel'][0],k,v0);q=np.unique(T.reshape(-1,3)[:,o].round(2),axis=0);print(k,v0);print(q)
show(0,70.5,[1,2]);show(1,250,[0,2]);show(1,377,[0,2]);show(0,30,[1,2]);show(1,320,[0,2])
# apex of cones: axis from bottom ring; radii per height along axis
m=load(TX,pieces=[0])
for i,p in enumerate(loops(m)[1:]):
    c,a,R,e=fit_circle(p);a=a*np.sign(a@N);d=m.vertices-c;h=d@a;r=np.linalg.norm(d-h[:,None]*a,axis=1);k=(r<42)&(abs(L(m.vertices)[:,0]-c[0])<36)&(h<40)&(abs(L(m.vertices)[:,1]-L(c)[0,1]-5)<46);print('hole',i,'ax',a);o=np.argsort(h[k]);
    if i in(0,3):print(np.c_[h[k],r[k],L(m.vertices[k])][o][::3])
B=S['bez'][0]
for i,q in enumerate(sorted(B.split(only_watertight=False),key=lambda q:-q.area)[:6]):
    lp=loops(q);print('bez',i,[(np.round(L(fit_circle(p)[0])[0],2).tolist(),(fit_circle(p)[1]).round(3).tolist(),round(fit_circle(p)[2],2)) for p in lp])
    if i in(0,3):
        c,a,R,e=fit_circle(lp[0]);a=a*np.sign(a@N);d=q.vertices-c;h=d@a;r=np.linalg.norm(d-h[:,None]*a,axis=1);print(np.unique(np.c_[h,r].round(2),axis=0))
