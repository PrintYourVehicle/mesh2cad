"""The game mesh's own fold edges near the body-line rows, for drawing on the triangle mesh."""
import geo,sys,numpy as np,pickle
sys.path.insert(0,geo.E7+'/scripts/skin')
from chains import chains
from scipy.spatial import cKDTree
import lines
near=cKDTree(np.vstack([lines.spl(lines.L[k],4.) for k in(('v',0),('v',1),('c',5))]));o=[]
for n in('front_clam_sym','door_left','cabin','rear_clam'):
    for P,l,a in chains(f'{geo.E7}/input/targets/{n}.obj',9,True,minlen=150):
        ok=near.query(P)[0]<18
        if ok.mean()>.7: o.append(P);print(n,len(P),round(l),round(a),P[0].round(),P[-1].round())
v=[P for P,l,a in chains(geo.E7+'/input/targets/front_clam_sym.obj',7,False,minlen=250) if np.abs(P[:,0]).min()>300 and np.ptp(P[:,1])>500];print(len(v))
pickle.dump(dict(body=o,valley=v[:1]),open(geo.os.path.expanduser('~/w/folds.pkl'),'wb'))
