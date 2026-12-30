"""STEP files: every part, one file per group, and the whole car. Read back and checked. args: parts | groups"""
from cad import *
import glob
from step_mat import COL
S_=OUT+'/cad';J={os.path.basename(f)[:-5]:json.load(open(f)) for f in sorted(glob.glob(PARTS+'/*.json'))}
def node(n):
    s=load(n);s.label=n;s.color=Color(*COL[J[n]['mat']][:3]);return s
def back(f):
    r=import_step(f);so=r.solids();return len(so),all(q.is_valid for q in so)
def grp(gs,f):
    ch=[]
    for g in gs:
        k=[node(n) for n in J if J[n]['group']==g]
        if k:ch.append(Compound(children=k,label=g))
    a=Compound(children=ch,label=f);export_step(a,f'{S_}/{f}.step');want=sum(J[n]['bodies'] for n in J if J[n]['group'] in gs)
    n,ok=back(f'{S_}/{f}.step');print(f,'solids',n,'expected',want,'valid',ok,round(os.path.getsize(f'{S_}/{f}.step')/1e6,1),'MB',flush=True)
if __name__=='__main__':
    os.makedirs(S_+'/parts',exist_ok=True);a=sys.argv[1]
    if a=='parts':
        bad=0
        for n in J:
            f=f'{S_}/parts/{n}.step';export_step(node(n),f);k,ok=back(f)
            if k!=J[n]['bodies'] or not ok:bad+=1;print('CHECK',n,k,J[n]['bodies'],ok)
        print('parts',len(J),'bad',bad)
    elif a=='body':grp(['body','glass'],'peel_p50_body')
    elif a=='mech':grp(['chassis','suspension','wheels','steering'],'peel_p50_chassis_and_running_gear');grp(['interior','controls'],'peel_p50_interior');grp(['lights','trim'],'peel_p50_lights_and_trim')
    elif a=='all':grp(['body','glass','chassis','suspension','wheels','steering','interior','controls','lights','trim'],'peel_p50_full_car')
