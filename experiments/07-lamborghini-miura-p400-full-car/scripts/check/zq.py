"""Numbers for the highlight quality and the fit, experiment 6 against 7, on the same places of the car.
Zebra wobble: along lines of the mesh that run lengthwise we take the surface normal every 5 mm, and compare it with itself smoothed over +-60 mm (deg rms)."""
import json,glob,numpy as np,trimesh,viz
from scipy.ndimage import gaussian_filter1d
def load6():
    X=[];T=[];N=[];o=0
    for f in ('front_clam','door_left','cabin','rear_clam'):
        a,t,_,_=viz.limit(f'out/{f}_06.json',4);X.append(a);T.append(t+o);N.append(viz.split_normals(a,t,12));o+=len(a)
    return np.vstack(X),np.vstack(T),np.vstack(N)
def load7():
    X=[];T=[];N=[];o=0
    for f in ('front_clam','door_left','cabin','rear_clam'):
        d=np.load(f'out/panels/{f}.npz');X.append(d['X']);T.append(d['Tri']+o);N.append(d['N']);o+=len(d['X'])
    return np.vstack(X),np.vstack(T),np.vstack(N)
def lines():
    """side: rays from +x at fixed heights; top of the front wing and hood: rays from above at fixed x"""
    y=np.arange(-2050,2050,5.);L=[]
    for z in (300,350,400,450,500,550): L.append((f'side z={z}',np.c_[np.full_like(y,2000),y,np.full_like(y,z)],[-1,0,0]))
    y=np.arange(-2050,-650,5.)
    for x in (100,250,550,650,720): L.append((f'top x={x}',np.c_[np.full_like(y,x),y,np.full_like(y,2000)],[0,0,-1]))
    return L
def wob(X,T,N):
    m=trimesh.Trimesh(X,T,process=False);o={}
    for n,O,d in lines():
        loc,ri,ti=m.ray.intersects_location(O,np.tile(np.array(d,float),(len(O),1)),multiple_hits=False);nn=np.full((len(O),3),np.nan)
        b=trimesh.triangles.points_to_barycentric(X[T[ti]],loc);q=np.einsum('ij,ijk->ik',b,N[ti]);q/=np.linalg.norm(q,axis=1)[:,None];p=np.full((len(O),3),np.nan);p[ri]=loc;nn[ri]=q;o[n]=(p,nn)
    return o
def main():
    """fairness as a curvature comb shows it: turning rate k = d(angle)/ds of the normal along each line; its bumps are what makes zebra stripes wiggle.
    Left out for both: 40 mm round the wheel-arch lips and openings and 20 mm round any edge (normal jumping > 3 deg in 5 mm)."""
    import skinlib as S
    from scipy.spatial import cKDTree
    from scipy.signal import find_peaks
    E=cKDTree(np.vstack([S.dens(S.load(c)[0],2.) for c in ('arch_front_base','arch_rear_base','hl_outer','vent','slot','mouth_up','mouth_low')]))
    A,B=wob(*load6()),wob(*load7());r={};tot=np.zeros(5)
    for n in A:
        ax=0 if n[0]=='s' else 2;pa,na=A[n];pb,nb=B[n];ok=np.isfinite(na[:,0])&np.isfinite(nb[:,0]);ok[ok]&=(np.linalg.norm(pa[ok]-pb[ok],axis=1)<15)&(E.query(pb[ok])[0]>40)
        for q in (na,nb):
            j=np.degrees(np.linalg.norm(np.diff(q*np.sign(q[:,ax:ax+1]),axis=0),axis=1));bad=np.where(~(j<3))[0]
            for i in bad: 
                if ok[max(i-1,0):i+3].any(): ok[max(i-4,0):i+5]=False
        out=np.zeros(5)
        for s in np.split(np.arange(len(ok)),np.where(np.diff(ok.astype(int))!=0)[0]+1):
            if not ok[s[0]] or len(s)<30: continue
            for i,q in enumerate((na[s],nb[s])):
                th=np.degrees(np.unwrap(np.arctan2(q[:,1]*np.sign(q[:,ax]),np.abs(q[:,ax]))));k=np.gradient(gaussian_filter1d(th,2),5.)[3:-3]
                out[1+i]+=len(find_peaks(k,prominence=.004)[0])+len(find_peaks(-k,prominence=.004)[0]);out[3+i]+=np.abs(np.diff(k)).sum()
            out[0]+=len(s)*.005
        if out[0]>0: r[n]=dict(metres=round(out[0],2),bumps06=int(out[1]),bumps07=int(out[2]),variation06=round(out[3],3),variation07=round(out[4],3));print(n,r[n]);tot+=out
    r['all']=dict(metres=round(tot[0],2),bumps_per_m06=round(tot[1]/tot[0],2),bumps_per_m07=round(tot[2]/tot[0],2),variation_per_m06=round(tot[3]/tot[0],3),variation_per_m07=round(tot[4]/tot[0],3));print(r['all'])
    json.dump(r,open('out/zebra_numbers.json','w'),indent=1)
main()
