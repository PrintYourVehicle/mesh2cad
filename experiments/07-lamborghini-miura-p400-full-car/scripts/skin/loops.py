import trimesh,numpy as np,collections
def loops(m):
    e=m.edges;s=np.sort(e,1);_,i,c=np.unique(s,axis=0,return_index=True,return_counts=True);nx=collections.defaultdict(list)
    for a,b in e[i[c==1]]: nx[a].append(b)
    out=[]
    while nx:
        s0=next(iter(nx));l=[s0]
        while l[-1] in nx:
            v=nx[l[-1]].pop()
            if not nx[l[-1]]: del nx[l[-1]]
            l.append(v)
            if v==s0: break
        out.append(np.array(l))
    return sorted(out,key=len,reverse=True)
def corners(P,win=12,deg=28):
    """closed polyline -> corner positions by turning over a window of win mm"""
    Q=P[:-1] if np.allclose(P[0],P[-1]) else P;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([Q,Q[:1]]),axis=0),axis=1))];L=s[-1];X=np.vstack([Q,Q[:1]])
    at=lambda q:np.stack([np.interp(np.mod(q,L),s,X[:,k]) for k in range(3)],-1)
    q=np.arange(0,L,1.);a=at(q)-at(q-win);b=at(q+win)-at(q);t=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',a,b)/np.linalg.norm(a,axis=1)/np.maximum(np.linalg.norm(b,axis=1),1e-9),-1,1)))
    r=[]
    for i in np.argsort(-t):
        if t[i]<deg: break
        if all(min(abs(q[i]-x),L-abs(q[i]-x))>win*1.5 for x,_ in r): r.append((q[i],t[i]))
    return at,L,sorted(r)
if __name__=='__main__':
    for n in ['front_clam_sym','door_left','cabin','rear_clam','tail_panel','sill_left']:
        m=trimesh.load(f'targets/{n}.obj',process=False,force='mesh');m.merge_vertices()
        for i,l in enumerate(loops(m)):
            P=m.vertices[l];at,L,r=corners(P)
            if P[:,0].max()<0 or L<60: continue
            print(n,i,'len',round(L),'x',P[:,0].min().round(),P[:,0].max().round(),'y',P[:,1].min().round(),P[:,1].max().round(),'corners',[(at(q).round().astype(int).tolist(),int(t)) for q,t in r if at(q)[0]>-2])
