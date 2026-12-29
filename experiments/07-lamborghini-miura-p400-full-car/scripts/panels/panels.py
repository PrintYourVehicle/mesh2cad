import json,sys,time,pickle,numpy as np,trimesh,skinlib as S,uvtrim as U,cut,details as DT
from scipy.spatial import cKDTree
from shapely.ops import unary_union
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepTools import BRepTools
D={'front_clam':dict(mesh='front_clam_sym',both=True,c=['g_front_b','fc_rear1','fc_rear2','fc_rear3','fc_bottom','arch_front_base','leg_bottom','tab1','tab2','chin_bottom','mouth_up','mouth_low','hl_outer','vent','slot'],base='arch_front_base'),
   'door_left':dict(mesh='door_left',both=False,c=['g_front_a','door_bottom','g_door_a','door_belt']),
   'quarter_left':dict(mesh='cabin',both=False,c=['g_door_b','cabin_front_up','cabin_crest','g_rear_b','cabin_bottom']),
   'rear_clam':dict(mesh='rear_clam',both=True,c=['g_rear_a','rear_crest','tail_edge','rear_step','arch_rear_base','rear_bottom','valance_front'],base='arch_rear_base')}
def build(name,verbose=True):
    d=D[name];m=trimesh.load(f'targets/{d["mesh"]}.obj',process=False,force='mesh');cs={}
    for c in d['c']:
        e={'mouth_up':0,'mouth_low':0,'chin_bottom':25}.get(c,25)
        cs[c]=U.curve3(c,False,e)
        if d['both']: cs[c+'~']=U.curve3(c,True,e)
    if name=='front_clam':
        ro,ri=DT.recess();cs['rec']=np.vstack([ro,ro[:1]]);inrec=__import__('shapely').Polygon(ro[:,:2])
    lo,hi=m.bounds;out=[];Fs=U.faces();rep=[]
    base=S.load(d['base'])[0] if 'base' in d else None
    if base is not None: _,bn,_=S.project(base);bt=np.gradient(base,axis=0);bk=cKDTree(base);mid=len(base)//2;bs=np.cross(bn,bt);bs*=np.sign(bs[mid,2])   # points up, away from the wheel
    for k,F in Fs.items():
        X=F.ev(F.gu)
        if not d['both'] and k[-1]=='L' or ((X>lo-30)&(X<hi+30)).all(1).sum()==0: continue
        if not d['both'] and X[:,0].max()<0: continue
        c,lines=U.cells(F,cs);keep=[]
        for q in c:
            uv=U.samples(q);x=F.ev(uv);n=F.normal(uv);cp,dd,ti=trimesh.proximity.closest_point(m,x)
            ok=(dd<9)&(np.abs(np.einsum('ij,ij->i',cp-x,n))>.86*dd-.35)&(np.abs(np.einsum('ij,ij->i',n,m.face_normals[ti]))>.75)
            if base is not None:
                y=x*np.where(x[:,:1]<0,[[-1,1,1]],[[1,1,1]]);b,i=bk.query(y);wheel=(b<45)&(np.einsum('ij,ij->i',y-base[i],bs[i])<0);ok&=~wheel
            if name=='front_clam' and x[0,2]>400 and inrec.contains(__import__('shapely').Point(*x[0,:2])): continue     # the recess opening
            if name=='front_clam' and k=='upper' and q.area<.1 and x[0,1]<-2150: continue     # sliver between the mouth edge and a face border: part of the opening
            r=ok.mean();rep.append((k,round(r,2),round(q.area,2),x[0].round().astype(int).tolist()))
            if r>.5: keep.append(q)
        if keep:
            u=unary_union([q.buffer(1e-9) for q in keep]) if len(keep)>1 else keep[0]
            for g in (u.geoms if u.geom_type=='MultiPolygon' else [u]):
                if g.area<2e-3: continue
                g=type(g)(g.exterior,[h for h in g.interiors if type(g)(h).area>1e-4]);out.append((k,g,lines))
    fs=[];ex=[];U.SPLIT.clear();U.SPLIT.extend(np.array(q) for q in json.load(open('curves/splits.json')))
    if name=='front_clam': ex=DT.recess_faces()
    for k,g,lines in out:
        try: fs.append(U.cad(Fs[k],g,lines))
        except Exception as e: print('  FAILED',k,e,round(g.area,2))
    if name=='front_clam': rf=ex;ex=DT.headlight()+DT.hole('vent',5,16)+DT.hole('slot',1.5,8.4)+DT.mouth()+DT.arch(True);ex+=[DT.mirror(f) for f in ex]+rf
    if name=='rear_clam': ex=DT.arch(False);ex+=[DT.mirror(f) for f in ex]
    fs+=ex;sh,fr,mu=cut.sew(fs,.06)
    if verbose:
        amb=[r for r in rep if .1<r[1]<.9 and r[2]>.02];print(name,len(fs),'faces from',sorted(set(o[0] for o in out)),'| free edges',fr,'multiple',mu,'valid',BRepCheck_Analyzer(sh).IsValid());print('  ambiguous cells',amb[:14])
    return sh,out
if __name__=='__main__':
    for n in sys.argv[1:] or D:
        t=time.time();sh,out=build(n);(getattr(BRepTools,'Write_s',None) or BRepTools.Write)(sh,f'out/{n}_skin.brep');V,T,K,N=cut.tess(sh,nrm=True);np.savez(f'out/{n}_skin.npz',X=V,Tri=T,K=K,N=N[T]);print('  ',V.shape,round(time.time()-t,1),'s')
