import geo,numpy as np,json,trimesh
from collections import Counter
o=geo.get()
def loops(V,F):
    F=[list(f) for f in F];c=Counter(tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in F for i in range(len(f)));e=[k for k,v in c.items() if v==1]
    import networkx as nx
    g=nx.Graph(e);return [np.array([V[i] for i in (nx.cycle_basis(g.subgraph(c)) or [list(c)])[0]]) for c in nx.connected_components(g)]
def rep(n,P):
    c=P.mean(0);u,s,vt=np.linalg.svd(P-c);q=(P-c)@vt.T;x,y=q[:,0],q[:,1];pl=np.abs(q[:,2]).max()
    M=np.c_[x*x,x*y,y*y,x,y];k=np.linalg.lstsq(M,np.ones(len(x)),rcond=None)[0];A=np.array([[k[0],k[1]/2],[k[1]/2,k[2]]]);c0=np.linalg.solve(-2*A,k[3:]);w=1+c0@A@c0;ev,R=np.linalg.eigh(A/w);ax=1/np.sqrt(ev);t=np.linspace(0,2*np.pi,4000);E=(np.c_[np.cos(t)*ax[0],np.sin(t)*ax[1]])@R.T+c0
    from scipy.spatial import cKDTree
    d=cKDTree(E).query(q[:,:2])[0];print(n,'pts',len(P),'semi-axes',ax.round(1),'off best ellipse: max',d.max().round(2),'rms',np.sqrt((d**2).mean()).round(2),'out of plane',pl.round(1))
def sel(Ls): return [l for l in Ls if len(l)>6 and 550<l[:,0].mean()<650 and -1850<l[:,1].mean()<-1750]
V,F=o['game']['front_clam'];m=trimesh.Trimesh(V,F,process=False);m.merge_vertices()
for l in sel(loops(np.array(m.vertices),m.faces)): rep('game',l)
X,Q,_=o['x6']['front_clam'];
for l in sel(loops(X,Q)): rep('06 surface',l)
c=o['cage6']['front_clam']
for l in sel(loops(np.array(c['P']),c['F'])): rep('06 cage',l)
for n in('hl_outer','hl_inner'): rep('07 '+n,np.array(json.load(open(geo.E7+f'/output/curves/{n}.json'))['pts']))
# ellipses in 3D for the pictures
import pickle
def ell(P):
    c=P.mean(0);u,s,vt=np.linalg.svd(P-c);q=(P-c)@vt.T;x,y=q[:,0],q[:,1];k=np.linalg.lstsq(np.c_[x*x,x*y,y*y,x,y],np.ones(len(x)),rcond=None)[0];A=np.array([[k[0],k[1]/2],[k[1]/2,k[2]]]);c0=np.linalg.solve(-2*A,k[3:]);ev,R=np.linalg.eigh(A/(1+c0@A@c0));t=np.linspace(0,2*np.pi,400,endpoint=False);E=np.c_[np.cos(t)/ev[0]**.5,np.sin(t)/ev[1]**.5]@R.T+c0
    n=vt[2]*np.sign(vt[2][2]);return c+E@vt[:2]+n*14,n,c
r={}
r['g']=ell(sel(loops(np.array(m.vertices),m.faces))[0]);r['6']=ell(sel(loops(X,Q))[0]);r['7']=ell(np.array(json.load(open(geo.E7+'/output/curves/hl_inner.json'))['pts']))
pickle.dump(r,open(geo.os.path.expanduser('~/w/ell.pkl'),'wb'));print({k:(v[1].round(3),v[2].round()) for k,v in r.items()})
