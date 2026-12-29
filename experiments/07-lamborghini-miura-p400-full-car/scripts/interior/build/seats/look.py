from itk import *
import glob
n=sorted(os.path.basename(p)[:-4] for p in glob.glob(SRC+'/seat*.obj'));print(n)
pal=[(.72,.72,.75),(.95,.7,.4),(.5,.75,.5),(.6,.6,.9),(.9,.5,.6),(.5,.8,.85),(.85,.85,.4)]
for side in ('seatL','seatR','seatBelt'):
    for k in n:
        if k.startswith(side):
            m=load(k);print('##',k,m.bounds.round(1).tolist(),len(m.faces),round(m.area));describe(m) if side!='seatR' else 0
for pre,o in(('seatL','lookL.png'),('seatBeltL','lookB.png')):
    M=[(load(k),pal[i%7]) for i,k in enumerate([k for k in n if k.startswith(pre)])]
    M=[(m.vertices,m.faces,c) for m,c in M]
    r=[ras.render(M,VIEWS.get(v,v) if isinstance(v,str) else v,(640,560),two_sided_tint=True) for v in('front34','rear34','front','left','top','bottom')]
    ras.tile([r[:3],r[3:]]).save(o)
