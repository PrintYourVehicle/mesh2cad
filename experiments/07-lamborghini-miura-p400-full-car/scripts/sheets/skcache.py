import sys,os,pickle;sys.path.insert(0,'.')
import skinlib
f='/tmp/skin7_cache.pkl'
if not (os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime(skinlib.SKIN)):
    d={}
    for l in (4,3): m=skinlib.skin(l);d[l]=(m.vertices.view(__import__('numpy').ndarray).copy(),m.faces.view(__import__('numpy').ndarray).copy())
    pickle.dump(d,open(f,'wb'))
import trimesh
for l,(v,t) in pickle.load(open(f,'rb')).items(): skinlib._c[l]=trimesh.Trimesh(v,t,process=False)
skinlib._c[5]=skinlib._c[4]
