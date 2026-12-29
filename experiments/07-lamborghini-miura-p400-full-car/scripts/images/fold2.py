import geo,lines,sys,numpy as np,json,trimesh
sys.path.insert(0,geo.E7+'/scripts/skin')
from chains import chains
from scipy.signal import savgol_filter
S={k:lines.surf(k) for k in('game','06','07')};lines.ref=S['07']
b0,b1=[lines.spl(lines.L[('v',j)],10.) for j in(0,1)]
r={}
ys=np.arange(-1950,2150,10.);at=lambda C:np.stack([np.interp(ys,C[k:,1],C[k:,i]) for i in range(3)],-1) if (k:=int(C[:,1].argmin()))>=0 else 0
A,B=at(b0),at(b1);f={k:np.fmax(lines.fold(m,A),lines.fold(m,B)) for k,m in S.items()}
r['body']=dict(y=ys.tolist(),**{k:v.tolist() for k,v in f.items()})
v=max((c for c in chains(geo.E7+'/input/targets/front_clam_sym.obj',7,False,minlen=250) if abs(c[0][:,0]).min()>300 and np.ptp(c[0][:,1])>500),key=lambda c:c[1])[0]
v=v[np.argsort(v[:,1])];y2=np.arange(v[0,1],v[-1,1],10.);C=np.stack([np.interp(y2,v[:,1],v[:,i]) for i in range(3)],-1);C=savgol_filter(C,31,2,axis=0)
g={k:lines.fold(m,C) for k,m in S.items()};r['valley']=dict(y=y2.tolist(),C=C.tolist(),**{k:w.tolist() for k,w in g.items()})
json.dump(r,open(geo.os.path.expanduser('~/w/fold2.json'),'w'))
print('body');[print(int(ys[i]),*[f'{k} {np.nanmedian(f[k][i:i+10]):.1f}' for k in S]) for i in range(0,len(ys),10)]
print('valley');[print(int(y2[i]),C[i].round().tolist(),*[f'{k} {np.nanmedian(g[k][i:i+8]):.1f}' for k in S]) for i in range(0,len(y2),8)]
print({k:trimesh.proximity.closest_point(m,C)[1].max().round(2) for k,m in S.items()})
