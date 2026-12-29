import sys;sys.path.insert(0,'..')
import os,json,numpy as np,trimesh,collections,viz
from scipy.spatial import cKDTree
os.chdir('.')
for n,t in(('rear_frame','rear_clam'),('rear_face','rear_clam'),('tail_panel','tail_panel')):
    c=json.load(open(f'sec/{n}.json'));F=np.array(c['F']);X,T,fo,Q=viz.limit(c,4);m=trimesh.load(f'targets/{t}.obj',process=False,force='mesh')
    s=trimesh.Trimesh(X,T,process=False);p,_=trimesh.sample.sample_surface(s,15000,seed=1);d=trimesh.proximity.closest_point(m,p)[1]
    if n=='rear_face':
        print('  by sheet',end=' ')
        ov=np.array(json.load(open('curves/taillight.json'))['pts']);from shapely.geometry import Polygon,Point;pg=Polygon(ov[:,[0,2]]);sel=np.array([not(pg.buffer(5).contains(Point(abs(a[0]),a[2])) and a[1]>2095) for a in p]);d=d[sel];p=p[sel];print('outside light opening p50 %.2f p90 %.2f p99 %.2f max %.1f'%(*np.percentile(d,[50,90,99]),d.max()),p[np.argmax(d)].round().tolist())
    e=collections.Counter(tuple(sorted((q[i],q[(i+1)%4]))) for q in F for i in range(4));v=collections.Counter(x for k in e for x in k);b={x for k,z in e.items() if z==1 for x in k}
    print(n,len(F),'quads; surface->mesh p50 %.2f p90 %.2f p99 %.2f max %.1f'%(*np.percentile(d,[50,90,99]),d.max()),'worst',p[np.argmax(d)].round().tolist(),'poles',sum(z!=4 for x,z in v.items() if x not in b),'multi-edges',sum(z>2 for z in e.values()))
    P=np.array(c['P']);print('  min edge',round(min(np.linalg.norm(P[a]-P[b]) for a,b in e),1),'symmetry',cKDTree(P).query(P*[-1,1,1])[0].max().round(4))
