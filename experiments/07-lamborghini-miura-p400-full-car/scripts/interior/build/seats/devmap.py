from src import *
from itk import _cp
import pickle
sh,c=pickle.load(open('seat.pkl','rb'))
def dm(t,cs,out,vs,lim=4,crop=None):
    S=[limit(q)[:2] for q in cs];S=trimesh.util.concatenate([trimesh.Trimesh(X,T,process=False) for X,T in S])
    m=t.subdivide_to_size(12);d=_cp(S,m.triangles_center)[1];sg=((m.triangles_center-_cp(S,m.triangles_center)[0])*m.face_normals).sum(1)
    k=np.clip(sg/lim,-1,1);col=np.where(k[:,None]>0,np.c_[np.ones_like(k),1-k,1-k],np.c_[1+k,1+k,np.ones_like(k)])
    bins=[(m.vertices,m.faces[(np.round(k*8)==b)],tuple(col[np.round(k*8)==b].mean(0))) for b in range(-8,9) if (np.round(k*8)==b).any()]
    ras.tile([[ras.render(bins,v,(700,600)) for v in vs]]).save(out)
if __name__=='__main__':dm(seat,[sh],'dm.png',[(.8,-.7,.5),(-.5,-.8,.6),(.75,.8,.5),(0,1,-.4)])
