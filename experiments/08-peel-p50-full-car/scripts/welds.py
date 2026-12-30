"""Weld lines of the frame: outer edges of one piece that lie on another piece. Writes work/welds.json and the frame split into its pieces."""
from chassis import *
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import trimesh
def onto(p,s):return Vertex(*p).distance_to(s)
def main():
    fr=frame();br=bodies(Compound(children=brackets()));N=(['R1']*2+['X1']*5+['O1','T1','P1','G1','G1','O1','T1','P1','G1','G1']+['O2','T2','P2','G2','G2','L3','L3']+['G3']*4+['M1']*2);print(len(fr),len(N))
    al=[(N[i],q) for i,s in enumerate(fr) for q in bodies(s)]+[('BR',b) for b in br];L=[];bb=[s.bounding_box() for _,s in al]
    for i,(n,s) in enumerate(al):
        ed=[e for f in s.faces() if f.area>30 for e in f.outer_wire().edges()];seen=set()
        for j,(m,t) in enumerate(al):
            if i==j or any(getattr(bb[i].min,k)>getattr(bb[j].max,k)+.6 or getattr(bb[j].min,k)>getattr(bb[i].max,k)+.6 for k in 'XYZ'):continue
            for e in ed:
                a,b=e.position_at(0),e.position_at(1);k=tuple(sorted((tuple(round(q,1) for q in a),tuple(round(q,1) for q in b))))
                if k in seen or e.length<6:continue
                P=[tuple(e.position_at(u)) for u in np.linspace(.0,1,max(5,int(e.length/8)))];on=[onto(p,t)<.35 for p in P]
                if sum(on)>=3:
                    r=[p for p,o in zip(P,on) if o]
                    if len(r)>=.4*len(P):seen.add(k);L.append(dict(a=n,b=m,ia=i,ib=j,p=[list(map(float,q)) for q in r]))
    # drop doubles found from both sides
    out=[];mid=[]
    for w in L:
        c=np.mean(w['p'],0)
        if any(np.linalg.norm(c-q)<1.2 for q in mid):continue
        mid.append(c);out.append(w)
    le=lambda w:float(np.linalg.norm(np.diff(np.array(w['p']),axis=0),axis=1).sum());print(len(out),'welds edges, metres',sum(map(le,out))/1000);json.dump(out,open(W+'/welds.json','w'))
    pc={}
    for i,(n,s) in enumerate(al):
        v,f=s.tessellate(.05,.1);pc[f'{n}_{i}']=dict(v=[list(q) for q in v],f=[list(q) for q in f])
    json.dump(pc,open(W+'/frame_pieces.json','w'));print(list(pc))
main()
