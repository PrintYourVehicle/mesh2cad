"""Read every delivered STEP back, one mesh per named body -> out/final.pkl {group: {part: (V, T, mat)}}. Everything downstream (pictures, .blend, STL, clash) uses this."""
import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *; import build123d as b, re
from concurrent.futures import ProcessPoolExecutor
GROUPS=['headlights','fog_lamps','nose','windows','rear','badges','race_kit','liners','roof_vent_cutters']
def leaves(s):
    ch=list(getattr(s,'children',()) or ())
    return [x for c in ch for x in leaves(c)] if ch else [s]
def one(g):
    prev=pickle.load(open(f'{OUT}/{g}.tess.pkl','rb')); L=leaves(read_step(f'{OUT}/{g}.step')); R={}
    for s in L:
        n=s.label
        if n not in prev:   # solids of a multi-solid part are labelled SOLID etc. under the part's name
            p=s.parent
            while p is not None and p.label not in prev: p=p.parent
            assert p is not None,(g,s.label); n=p.label
        V,T=tess(s,*((.02,.05) if 'headlight_lens' in n else (.08,.16))); m=prev[n][2]   # the fluted lens needs a finer mesh
        if n in R: a,t,_=R[n]; R[n]=(np.vstack([a,V]),np.vstack([t,T+len(a)]),m)
        else: R[n]=(V,T,m)
    miss=set(prev)-set(R); return g,(R if not miss else miss)
if __name__=='__main__':
    P=f'{OUT}/final.pkl'; D=pickle.load(open(P,'rb')) if os.path.exists(P) else {}
    with ProcessPoolExecutor(4) as ex:
        for g,R in ex.map(one,sys.argv[1:] or GROUPS): 
            if isinstance(R,set): print('NAMES LOST',g,R); continue
            D[g]=R; print(g,len(R),sum(len(t) for _,t,_ in R.values()))
    pickle.dump(D,open(P,'wb'))
