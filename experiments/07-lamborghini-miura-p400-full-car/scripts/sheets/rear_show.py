import sys;sys.path.insert(0,'..')
import os,json,numpy as np,viz,skinlib as S
from PIL import Image
os.chdir('.');mode=sys.argv[1];parts=[];L=[]
def clean(m):      # skin cut for display only
    return m
for n in('rear_frame','rear_face','tail_panel'):
    X,T,fo,Q=viz.limit(f'sec/{n}.json',4);parts.append((X,T,viz.split_normals(X,T,14)))
    if mode=='shade': L+=viz.patch_lines(X,Q,fo,(20,20,200))
m=S.skin(4);c=m.triangles_center
te,_=S.load('tail_edge');cr,_=S.load('rear_crest')
cx=np.interp(c[:,1],cr[:,1],cr[:,0]);keep=(c[:,1]>835)&~((c[:,2]>540)&(c[:,0]<cx))
o=np.argsort(te[:,2]);keep&=c[:,1]<np.where(c[:,2]>555,2165,np.interp(c[:,2],te[o,2],te[o,1]))
k=np.array(m.faces)[keep];X=np.array(m.vertices);N=np.array(m.vertex_normals)
for sg in(1,-1):
    D=[sg,1,1];parts.append((X*D,k[:,::sg],N[k[:,::sg]]*D))
for C in('tail_edge','rear_crest'): L.append((S.load(C)[0],(255,0,255)))
q,_=S.load('taillight');L.append((np.vstack([q,q[:1]]),(0,200,0)))
V=dict(a=((2600,4400,1900),(300,1500,500),20),b=((1300,4300,700),(400,2150,350),15),c=((-900,-300,2600),(450,1400,600),24),d=((1700,3300,1000),(650,2110,430),11))
ims=[viz.render(parts,viz.cam(*V[v][:3],1100,740),mode=mode,cols=[(.95,.5,.1),(.3,.7,.9),(.6,.9,.3),(.75,.75,.75),(.75,.75,.75)],lines=L) for v in 'abcd']
W=Image.new('RGB',(2200,1480));[W.paste(i,(1100*(j%2),740*(j//2))) for j,i in enumerate(ims)];W.save(f'img/rear_{mode}.png')
