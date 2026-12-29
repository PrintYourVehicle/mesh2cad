import sys,numpy as np,viz
from PIL import Image
def parts(names):
    o=[]
    for n in names:
        d=np.load(n if n.endswith('.npz') else f'out/{n}.npz');o.append((d['X'],d['Tri'],d['N'] if 'N' in d else viz.split_normals(d['X'],d['Tri'],12)))
    return o
if __name__=='__main__':
    out,mode,views=sys.argv[1:4];p=parts(sys.argv[4:]);cols=[(.85,.42,.1),(.3,.55,.85),(.4,.75,.4),(.8,.75,.3),(.7,.4,.7),(.5,.8,.8),(.8,.5,.5),(.6,.6,.6)]
    ims=[viz.render(p,viz.camera(v,1100,740),mode=mode,cols=[cols[i%8] for i in range(len(p))],stripes=22) for v in views.split(',')];W=Image.new('RGB',(2200 if len(ims)>1 else 1100,740*((len(ims)+1)//2)));[W.paste(i,(1100*(k%2),740*(k//2))) for k,i in enumerate(ims)];W.save(out)
