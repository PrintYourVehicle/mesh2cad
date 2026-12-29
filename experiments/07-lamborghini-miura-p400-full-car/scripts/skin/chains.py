import trimesh,numpy as np,collections,sys
def chains(f,lo,convex=True,half=True,minlen=150):
    m=trimesh.load(f,process=False,force='mesh');m.merge_vertices();V=np.array(m.vertices)
    a=np.degrees(m.face_adjacency_angles);s=(a>lo)&(m.face_adjacency_convex==convex);ed=m.face_adjacency_edges[s];a=a[s]
    if half: k=(V[ed][:,:,0]>-1).all(1);ed=ed[k];a=a[k]
    adj=collections.defaultdict(list);ang={}
    for e,g in zip(ed,a): adj[e[0]].append(e[1]);adj[e[1]].append(e[0]);ang[tuple(sorted(e))]=g
    # straightest continuation walk
    used=set();out=[]
    def walk(p,q):
        ch=[p,q];used.add(tuple(sorted((p,q))))
        while 1:
            d=V[ch[-1]]-V[ch[-2]];d/=np.linalg.norm(d);best=None
            for r in adj[ch[-1]]:
                k=tuple(sorted((ch[-1],r)))
                if k in used: continue
                e=V[r]-V[ch[-1]];c=e@d/np.linalg.norm(e)
                if c>.75 and (best is None or c>best[0]): best=(c,r,k)
            if not best: return ch
            used.add(best[2]);ch.append(best[1])
    for k in sorted(ang,key=lambda k:-ang[k]*np.linalg.norm(V[k[0]]-V[k[1]])):
        if k in used: continue
        f=walk(*k);b=walk(k[1],k[0]) if False else None
        g=[k[1],k[0]];used.discard(k);g=walk(k[1],k[0]);ch=g[::-1]+f[2:]
        L=np.linalg.norm(np.diff(V[ch],axis=0),axis=1).sum()
        if L>minlen: out.append((V[ch],L,np.mean([ang[tuple(sorted(e))] for e in zip(ch[:-1],ch[1:])])))
    return out
if __name__=='__main__':
    for n in ['front_clam_sym','door_left','cabin','rear_clam']:
        for cv in (True,False):
            for i,(P,L,a) in enumerate(chains(f'targets/{n}.obj',float(sys.argv[1]),cv)):
                print(n,'convex' if cv else 'concave',i,len(P),round(L),round(a,1),P[0].round().tolist(),P[len(P)//2].round().tolist(),P[-1].round().tolist())
