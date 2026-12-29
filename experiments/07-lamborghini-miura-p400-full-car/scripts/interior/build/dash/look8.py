from dk import *
def prof(ns,c,a):
    a=unit(a);V=np.vstack([load(n).vertices for n in ns])-c;h=V@a;r=np.linalg.norm(V-h[:,None]*a,axis=1);print(sorted(set(zip((h*2).round()/2,(r*5).round()/5))))
prof(['dashStructure_a.blkplastic_sgl','dashStructure_a.aluminum_ridgesnoise_001'],np.array([666.05,-485.2,363.8]),(-.02,-.5,.868))
prof(['dashStructure_a.chrome'],np.array([655.65,-378.8,519.1]),(.2,.98,0))
m=load('vents_a.blkplastic_lgl',box=((-100,-9e3,0),(100,9e3,9e3)));V=np.unique(m.vertices.round(1),axis=0);print(V.tolist())
