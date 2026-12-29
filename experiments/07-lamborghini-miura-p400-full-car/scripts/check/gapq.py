"""angle between the two panels' surfaces across each shut line, experiment 6 against 7 (deg)"""
import numpy as np,trimesh,json,viz,skinlib as S
def m7(n): d=np.load(f'out/panels/{n}.npz');return trimesh.Trimesh(d['X'],d['Tri'],process=False),d['N']
def m6(n): X,T,_,_=viz.limit(f'out/{n}_06.json',4);return trimesh.Trimesh(X,T,process=False),viz.split_normals(X,T,12)
r={}
for g,a,b in(('g_front','front_clam','door_left'),('g_door','door_left','cabin'),('g_rear','cabin','rear_clam')):
    P=S.load(g+'_mid')[0];n=len(P);P=P[int(.06*n):int(.94*n)]
    for v,f in((6,m6),(7,m7)):
        N=[];W=[]
        for p in(a,b):
            m,nn=f(p);cp,d,t=trimesh.proximity.closest_point(m,P);bc=trimesh.triangles.points_to_barycentric(m.triangles[t],cp);q=np.einsum('ij,ijk->ik',bc,nn[t]);N.append(q/np.linalg.norm(q,axis=1)[:,None]);W.append(cp)
        A=np.degrees(np.arccos(np.clip((N[0]*N[1]).sum(1),-1,1)));w=np.linalg.norm(W[0]-W[1],axis=1);r[f'{g} exp0{v}']=dict(angle_p50=round(float(np.median(A)),2),angle_p95=round(float(np.percentile(A,95)),2),gap_min=round(float(w.min()),1),gap_max=round(float(w.max()),1));print(g,v,r[f'{g} exp0{v}'])
json.dump(r,open('out/gaps.json','w'),indent=1)
