"""Minimal IGES 5.3 writer: 128 B-spline surfaces, 126 curves, 102 composite, 142 curve-on-surface, 144 trimmed surface."""
import numpy as np, datetime
class IGES:
    def __init__(s): s.ents=[]  # (type, params list, form)
    def add(s,etype,params,form=0,status='00000000'):
        s.ents.append((etype,params,form,status)); return 2*len(s.ents)-1  # DE pointer
    def curve(s,ctrl,knots,deg,planar=False):
        ctrl=np.asarray(ctrl,float); K=len(ctrl)-1
        p=[K,deg,1 if planar else 0,0,1,0]+list(knots)+[1.0]*(K+1)
        for c in ctrl: p+=list(c) if len(c)==3 else [c[0],c[1],0.0]
        p+=[knots[deg],knots[-deg-1]]+([0.0,0.0,1.0] if planar else [0.0,0.0,0.0])
        return s.add(126,p)
    def surface(s,net,tu,tv,ku,kv):
        net=np.asarray(net,float); K1=net.shape[0]-1; K2=net.shape[1]-1
        p=[K1,K2,ku,kv,0,0,1,0,0]+list(tu)+list(tv)+[1.0]*((K1+1)*(K2+1))
        for j in range(K2+1):
            for i in range(K1+1): p+=list(net[i,j])
        p+=[tu[ku],tu[-ku-1],tv[kv],tv[-kv-1]]
        return s.add(128,p)
    def composite(s,des): return s.add(102,[len(des)]+des)
    def cos(s,srf,cptr,bptr=0): return s.add(142,[0,srf,bptr,cptr,1 if bptr else 2])
    def trimmed(s,srf,outer,inners): return s.add(144,[srf,1,len(inners),outer]+inners)
    def write(s,path,name='hood'):
        def fmt(v):
            if isinstance(v,(int,np.integer)): return str(int(v))
            return ('%.10E'%v).replace('E','D') if abs(v)>1e6 else repr(float(round(v,10)))
        def hstr(t): return '%dH%s'%(len(t),t)
        now=datetime.datetime(2026,12,11).strftime('%Y%m%d.%H%M%S')
        G=[hstr(','),hstr(';'),hstr(name),hstr(name+'.igs'),hstr('sc2cad'),hstr('sc2cad'),32,38,6,308,15,hstr(name),1.0,2,hstr('MM'),1,0.25,hstr(now),0.001,2000.0,hstr(''),hstr(''),11,0,hstr(now)]
        def pack(items,sec,start=1,width=72,de=None):
            lines=[];cur=''
            for i,it in enumerate(items):
                tok=(it if isinstance(it,str) else fmt(it))+(';' if i==len(items)-1 else ',')
                if len(cur)+len(tok)>width: lines.append(cur); cur=''
                while len(tok)>width: lines.append(tok[:width]); tok=tok[width:]
                cur+=tok
            if cur: lines.append(cur)
            if de is None: return ['%-72s%s%7d'%(l,sec,start+k) for k,l in enumerate(lines)]
            return ['%-64s%8d%s%7d'%(l,de,sec,start+k) for k,l in enumerate(lines)]
        S=['%-72sS%7d'%('NURBS reconstruction of 911 GT3 hood (half/full), units mm',1)]
        Gl=pack(G,'G'); Dl=[];Pl=[]
        for i,(t,p,form,st) in enumerate(s.ents):
            de=2*i+1; pl=pack([t]+p,'P',len(Pl)+1,64,de)
            Dl.append('%8d%8d%8d%8d%8d%8d%8d%8d%8sD%7d'%(t,len(Pl)+1,0,0,0,0,0,0,st,de))
            Dl.append('%8d%8d%8d%8d%8d%8s%8s%8s%8dD%7d'%(t,0,0,len(pl),form,'','','',0,de+1))
            Pl+=pl
        T='S%7dG%7dD%7dP%7d%40sT%7d'%(len(S),len(Gl),len(Dl),len(Pl),'',1)
        open(path,'w').write('\n'.join(S+Gl+Dl+Pl+[T])+'\n')
