from dk import *
Vt=[load('vents_a.blkplastic_lgl'),load('vents_a.exhausthole')]
C=[(.75,.7,.6),(.3,.5,.8),(.8,.4,.4),(.4,.8,.4)]
def pic(ms,views,name,crop=None):
    r=[]
    for d in views:
        L=[(m.vertices[e],(.1,.1,.3),.5) for m in ms for e in m.edges_unique]
        r.append(ras.render([(m.vertices,m.faces,C[i%4]) for i,m in enumerate(ms)],d,(620,420),lines=L,crop=crop,two_sided_tint=True))
    ras.tile([r]).save(name)
for i,(b) in enumerate([((-100,-9e3,0),(100,9e3,9e3)),((440,-9e3,0),(600,9e3,9e3))]):
    pic([load('vents_a.blkplastic_lgl',box=b),load('vents_a.exhausthole',box=b)],[(0,0,1),(.3,1,.5),(1,.0,.0)],f'v{i}.png')
pic([load('dashPad_a.chrome'),load('dashPad_a.aluminum_brushed'),load('dashPad_a.plastic_smooth_colored')],[(0,1,0),(.6,1,.5),(1,0,0)],'k0.png')
pic([load('dashStructure_a.chrome')],[(0,1,0),(.6,1,.5),(1,0,0)],'k1.png')
pic([load('dashStructure_a.blkplastic_ridges_001'),load('dashStructure_a.blkplastic_sgl'),load('dashStructure_a.aluminum_ridgesnoise_001')],[(0,1,0),(.6,1,.5),(1,0,0)],'k2.png')
from PIL import Image
ims=[Image.open(f) for f in('v0.png','v1.png','k0.png','k1.png','k2.png')];o=Image.new('RGB',(ims[0].width,sum(i.height for i in ims)));y=0
for i in ims:o.paste(i,(0,y));y+=i.height
o.save('small.png')
def prof(m,axis,name):
    a=unit(axis);c=m.bounds.mean(0);V=m.vertices-c;h=V@a;r=np.linalg.norm(V-h[:,None]*a,axis=1);print(name,c.round(2),sorted(set(zip(h.round(1).tolist(),r.round(1).tolist()))))
prof(load('dashPad_a.chrome'),(0,1,0),'lighter chrome');prof(load('dashPad_a.aluminum_brushed'),(0,1,0),'alu')
m=load('dashStructure_a.chrome');print(np.unique(m.vertices.round(1),axis=0).tolist())
for n in('dashStructure_a.blkplastic_ridges_001','dashStructure_a.blkplastic_sgl','dashStructure_a.aluminum_ridgesnoise_001'):
    print(n,np.unique(load(n).vertices.round(1),axis=0).tolist())
v=load('vents_a.blkplastic_lgl')
for q in v.split(only_watertight=False)[:2]:print('vent',np.unique(q.vertices.round(1),axis=0).tolist())
v=load('vents_a.exhausthole')
for q in v.split(only_watertight=False)[:2]:print('hole',np.unique(q.vertices.round(1),axis=0).tolist())
