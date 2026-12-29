"""Make the plain-grid sheets meet the skin exactly: (1) lay each joining sheet edge on the skin, (2) take that edge itself as the skin's trim curve.
curves/splits.json keeps the sheet corners, where the trimmed edge has to be split too. Starts from sec_before_join/."""
import json,shutil,numpy as np,secnurbs as Q,skinlib as S
from scipy.interpolate import BSpline
from scipy.spatial import cKDTree
def basis(n,m=400):
    """edge curve of a sheet row with n control points (ghost ends 2a-b) sampled at m parameters -> (m,n)"""
    A=np.zeros((n+2,n));A[1:-1]=np.eye(n);A[0,0],A[0,1]=2,-1;A[-1,-1],A[-1,-2]=2,-1;t=np.linspace(0,n-1,m);return np.array([BSpline(np.arange(n+6)-3.,np.eye(n+2)[i],3)(np.clip(t,0,n-1-1e-9)) for i in range(n+2)]).T@A
def proj(a): s=np.where(a[:,:1]<0,-1.,1.)*[[1,0,0]]+[[0,1,1]];q,_,d=S.project(a*s);return q*s,d
orig={n:S.load(n)[0] for n in('door_belt','cabin_crest','rear_crest','tail_edge')};orig={n:(np.array(json.load(open(f'curves/{n}_first.json'))['pts']) if __import__('os').path.exists(f'curves/{n}_first.json') else P) for n,P in orig.items()}
for n,P in orig.items(): S.save(n+'_first',P)
K={n:cKDTree(S.dens(P,.3)) for n,P in orig.items()};found={n:[] for n in K};splits=[]
for s in('door_frame','cabin_main','rear_frame','rear_face'):
    c=json.load(open(f'sec_before_join/{s}.json'));
    if s=='rear_face': c=Q.refine(Q.fix(c))
    if s=='rear_frame':                                 # the opening lip was two halves with a seam on the centre line: weld them
        A=np.array(c['P']);z={}
        for fs,G,ok in Q.grids(dict(c,crease_s=[10]*len(c['crease']))):
            v=np.unique(G[G>=0]);x=A[v,0]
            if x.min()>-1 or x.max()<1:
                for w in v[abs(x)<.5]: c['P'][w][0]=0.;z.setdefault(tuple(np.round(A[w,1:],2)),[]).append(int(w))
        mp={w:L[0] for L in z.values() for w in L};c['F']=[[mp.get(v,v) for v in q] for q in c['F']];u=sorted({v for q in c['F'] for v in q}|{v for e in c['crease'] for v in e});nw={v:i for i,v in enumerate(u)};c['F']=[[nw[v] for v in q] for q in c['F']];c['crease']=[[nw[v] for v in e] for e in c['crease']];c['corners']=[nw[v] for v in c['corners'] if v in nw];c['P']=[c['P'][v] for v in u]
        for k in ('pins','pin_xyz','parts','mir'): c.pop(k,None)
        print('welded',len(z),'centre points')
    P=np.array(c['P'],float);todo=[]
    for fs,G,ok in Q.grids(dict(c,crease_s=[10]*len(c['crease']))):
        if not ok: continue
        for r0,r1 in((G[0],G[1]),(G[-1],G[-2]),(G[:,0],G[:,1]),(G[:,-1],G[:,-2])):
            B=basis(len(r0));e=B@P[r0];a=np.abs(e[:,:1])*[[1,0,0]]+e*[[0,1,1]]
            for n,k in K.items():
                d=k.query(a)[0]
                if np.median(d)<1.5 and np.linalg.norm(e[-1]-e[0])>4: todo.append((n,r0.copy(),r1.copy(),B,d))
    D=np.zeros_like(P);W=np.zeros(len(P))
    for it in range(6):
        for n,r0,r1,B,d in todo:
            e=B@P[r0];q,off=proj(e);w=(d<3)*1.;R=(q-e)*w[:,None];M=np.vstack([B*w[:,None],.05*np.eye(len(r0))]);x=np.linalg.lstsq(M,np.vstack([R,np.zeros((len(r0),3))]),rcond=None)[0];P[r0]+=x;P[r1]+=.5*x*(len(set(r1))==len(r1))
    if s=='rear_face':                                  # where the bevel narrows to its tip, the rows between its two edges are spaced evenly (no crossing)
        for fs,G,ok in Q.grids(dict(c,crease_s=[10]*len(c['crease']))):
            if not ok: continue
            G=G if G.shape[0]>G.shape[1] else G.T
            if G.shape[1]!=5: continue
            for g in G:
                w=np.linalg.norm(P[g[0]]-P[g[-1]]);k=np.clip((26-w)/12,0,1);t=np.linspace(0,1,len(g))[:,None];P[g[1:-1]]=((1-k)*P[g]+k*(P[g[0]]*(1-t)+P[g[-1]]*t))[1:-1]
    for n,r0,r1,B,d in todo:
        e=B@P[r0];q,off=proj(e);g=d<3;print(s,n,'edge off the skin before/after: ',round(float(proj(B@np.array(c['P'],float)[r0])[1][g].max()),3),round(float(off[g].max()),4),'moved',np.linalg.norm(P-np.array(c['P'],float),axis=1)[r0].max().round(2))
        if e[:,0].mean()>0: found[n].append(q[g])
        for z in (q[g][0],q[g][-1]): splits.append(z.tolist())
    c['P']=P.tolist();json.dump(c,open(f'sec/{s}.json','w'))
for n,L in found.items():
    O=S.dens(orig[n],1.)
    for E in L:                                         # replace the stretch of the old curve that this edge covers
        k=cKDTree(O);i,j=k.query(E[0])[1],k.query(E[-1])[1]
        if i>j: E=E[::-1];i,j=j,i
        a,b=O[:max(i-1,0)],O[j+2:];O=np.vstack([a if len(a)>3 else a[:0],E,b if len(b)>3 else b[:0]])
    S.save(n,O);print(n,len(L),'edges; curve steps max',np.linalg.norm(np.diff(O,axis=0),axis=1).max().round(2),O[0].round(1),O[-1].round(1))
json.dump(splits,open('curves/splits.json','w'))
