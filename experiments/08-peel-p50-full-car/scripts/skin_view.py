import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *;from rq import *
import vtk,json
from vtk.util.numpy_support import numpy_to_vtk
def zebra(s,v,t,n,view,freq=9):
    v=np.asarray(v);n=np.asarray(n)
    view=np.array(view,float);view/=np.linalg.norm(view);r=2*(n@view)[:,None]*n-view
    c=(np.sin(freq*np.arctan2(r[:,2],np.hypot(r[:,0],r[:,1]))*2)>0)*200+40
    p=pd(v,t,180);p=vtk.vtkPolyData();P=vtk.vtkPoints();P.SetData(numpy_to_vtk(v.astype(float),deep=1));p.SetPoints(P)
    from vtk.util.numpy_support import numpy_to_vtkIdTypeArray
    C=vtk.vtkCellArray();a=np.hstack([np.full((len(t),1),3),t]).astype(np.int64).ravel();C.SetCells(len(t),numpy_to_vtkIdTypeArray(a,deep=1));p.SetPolys(C)
    q=np.arctan2(r[:,2],np.hypot(r[:,0],r[:,1]))/np.pi+.5;tc=np.c_[q*freq,np.zeros(len(q))].astype(np.float32);p.GetPointData().SetTCoords(numpy_to_vtk(tc,deep=1))
    im=vtk.vtkImageData();im.SetDimensions(64,2,1);im.AllocateScalars(vtk.VTK_UNSIGNED_CHAR,3)
    for i in range(64):
        g=30 if i<32 else 240
        for j in(0,1):
            for k in range(3):im.SetScalarComponentFromFloat(i,j,0,k,g)
    T=vtk.vtkTexture();T.SetInputData(im);T.InterpolateOn();T.RepeatOn()
    m=vtk.vtkPolyDataMapper();m.SetInputData(p);a=vtk.vtkActor();a.SetMapper(m);a.SetTexture(T);a.GetProperty().LightingOff();s.r.AddActor(a)
if __name__=='__main__':
    f=sys.argv[1];d=np.load(f'{W}/{f}.npz');X,T=d['X'],d['T'];n=trimesh.Trimesh(X,T,process=False).vertex_normals
    ims=[]
    for v in[(-1,-1,.5),(-1,1,.4),(-1,0,.15),(0,-1,.3)]:
        s=Scene((1000,850));s.add(X,T,(.95,.45,.1),feat=180);ims.append(s.shot(v,zoom=1.25))
        s=Scene((1000,850));zebra(s,X,T,n,v);ims.append(s.shot(v,zoom=1.25))
    sheet(ims,4,f'{W}/{f}_z.png')
    s=Scene((1000,850));s.add(X,T,(.95,.45,.1),feat=180);sheet([s.shot(v,up=(0,1,0) if abs(v[2])==1 and v[0]==0 else (0,0,1)) for v in[(1,1,-.8),(1,-1,-.7),(-1,1,-1),(0,0,-1)]],2,f'{W}/{f}_u.png')
