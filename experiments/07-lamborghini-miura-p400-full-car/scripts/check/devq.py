"""area-uniform deviation both ways against the peeled game mesh, per panel (same measure as experiment 6: finished surface against target mesh)"""
import json,numpy as np,trimesh
r={}
import sys
if len(sys.argv)>1: r=json.load(open('out/deviation.json'))
for n,t in dict(front_clam='front_clam_sym',cabin='cabin',rear_clam='rear_clam',tail_panel='tail_panel',door_left='door_left',sill_left='sill_left').items():
    if len(sys.argv)>1 and n not in sys.argv[1:]: continue
    d=np.load(f'out/panels/{n}.npz');a=trimesh.Trimesh(d['X'],d['Tri'],process=False);b=trimesh.load(f'targets/{t}.obj',process=False,force='mesh');np.random.seed(0)
    p=trimesh.sample.sample_surface(a,40000)[0];q=trimesh.sample.sample_surface(b,40000)[0];x=trimesh.proximity.closest_point(b,p)[1];y=trimesh.proximity.closest_point(a,q)[1]
    v=b.vertices[np.unique(b.faces)];z=trimesh.proximity.closest_point(a,v)[1]
    r[n]={k:[round(float(np.percentile(w,s)),2) for s in(50,90,99,100)] for k,w in(('surface_to_mesh',x),('mesh_to_surface',y),('mesh_vertices_to_surface',z))};r[n]['area_m2']=round(a.area/1e6,3);print(n,r[n],flush=True)
json.dump(r,open('out/deviation.json','w'),indent=1)
