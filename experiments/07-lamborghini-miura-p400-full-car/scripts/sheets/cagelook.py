import sys;sys.path.insert(0,'..')
import viz,trimesh,numpy as np,json
from PIL import Image
def cagelines(c,half=True):
    P=np.array(c['P']);cr={tuple(sorted(e)):s for e,s in zip(c['crease'],c.get('crease_s',[10]*len(c['crease'])))};L=[]
    seen=set()
    for q in c['F']:
        for a,b in zip(q,q[1:]+q[:1]):
            k=tuple(sorted((a,b)))
            if k in seen: continue
            seen.add(k);L.append((P[[a,b]],(230,0,200) if k in cr else (30,60,230)))
    return L
if __name__=='__main__':
    ims=[]
    for n,e,t,f in (('cabin',(2600,-2600,2200),(250,100,700),24),('cabin',(2200,2800,2000),(350,600,700),20),('door_left',(3500,-600,1500),(750,150,650),20),('sill_left',(3500,1500,500),(750,50,90),28)):
        c=json.load(open(f'../out/{n}_06.json'));m=trimesh.load(f'../targets/{n}.obj',process=False,force='mesh');X=np.array(m.vertices);T=np.array(m.faces)
        ims.append(viz.render([(X,T,viz.split_normals(X,T,20))],viz.cam(e,t,f,1000,700),mode='shade',cols=[(.8,.8,.8)],lines=cagelines(c)))
        print(n,len(c['F']),len(c['P']),len(c['crease']),set(c.get('crease_tag',[])),set(c['crease_s']))
    W=Image.new('RGB',(2000,1400));[W.paste(i,(1000*(k%2),700*(k//2))) for k,i in enumerate(ims)];W.save('../img/sec_a.png')
