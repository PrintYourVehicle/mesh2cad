# quick software-ish renders of raw meshes with vtk offscreen
import vtk,numpy as np
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
def pd(v,t,feat=35):
    p=vtk.vtkPolyData();P=vtk.vtkPoints();P.SetData(numpy_to_vtk(np.asarray(v,float),deep=1));p.SetPoints(P)
    c=vtk.vtkCellArray();a=np.hstack([np.full((len(t),1),3),t]).astype(np.int64).ravel();c.SetCells(len(t),numpy_to_vtkIdTypeArray(a,deep=1));p.SetPolys(c)
    n=vtk.vtkPolyDataNormals();n.SetInputData(p);n.SetFeatureAngle(feat);n.ConsistencyOff();n.SplittingOn();n.Update();return n.GetOutput()
class Scene:
    def __init__(s,size=(1000,800),bg=(1,1,1)):
        s.r=vtk.vtkRenderer();s.r.SetBackground(*bg);s.w=vtk.vtkRenderWindow();s.w.SetOffScreenRendering(1);s.w.SetSize(*size);s.w.AddRenderer(s.r);s.w.SetMultiSamples(4)
        l=vtk.vtkLightKit();l.AddLightsToRenderer(s.r)
    def add(s,v,t,col=(.7,.7,.75),op=1,edges=False,feat=35,back=None):
        m=vtk.vtkPolyDataMapper();m.SetInputData(pd(v,t,feat));m.ScalarVisibilityOff();a=vtk.vtkActor();a.SetMapper(m);q=a.GetProperty();q.SetColor(*col);q.SetOpacity(op);q.SetSpecular(.3);q.SetSpecularPower(30)
        if edges:q.EdgeVisibilityOn();q.SetEdgeColor(.1,.1,.1);q.SetLineWidth(.6)
        if back: b=vtk.vtkProperty();b.SetColor(*back);a.SetBackfaceProperty(b)
        s.r.AddActor(a);return a
    def lines(s,segs,col=(1,0,.5),w=3):
        P=vtk.vtkPoints();C=vtk.vtkCellArray()
        for L in segs:
            C.InsertNextCell(len(L))
            for p in L:C.InsertCellPoint(P.InsertNextPoint(*p))
        d=vtk.vtkPolyData();d.SetPoints(P);d.SetLines(C);m=vtk.vtkPolyDataMapper();m.SetInputData(d);a=vtk.vtkActor();a.SetMapper(m);a.GetProperty().SetColor(*col);a.GetProperty().SetLineWidth(w);a.GetProperty().LightingOff();s.r.AddActor(a)
    def shot(s,d,file=None,up=(0,0,1),zoom=1,focus=None,ortho=True,dist=None):
        c=s.r.GetActiveCamera();b=s.r.ComputeVisiblePropBounds();f=focus if focus is not None else [(b[0]+b[1])/2,(b[2]+b[3])/2,(b[4]+b[5])/2]
        d=np.array(d,float);d/=np.linalg.norm(d);c.SetFocalPoint(*f);c.SetPosition(*(np.array(f)+d*(dist or 5000)));c.SetViewUp(*up);c.SetParallelProjection(ortho)
        if dist is None:s.r.ResetCamera();c.SetFocalPoint(*f);c.SetPosition(*(np.array(f)+d*c.GetDistance()));c.Zoom(zoom)
        s.r.ResetCameraClippingRange();s.w.Render();g=vtk.vtkWindowToImageFilter();g.SetInput(s.w);g.ReadFrontBufferOff();g.Update();im=g.GetOutput();x,y,_=im.GetDimensions()
        from vtk.util.numpy_support import vtk_to_numpy
        A=vtk_to_numpy(im.GetPointData().GetScalars()).reshape(y,x,-1)[::-1]
        if file:
            from PIL import Image;Image.fromarray(A).save(file)
        return A
def sheet(ims,cols,file):
    from PIL import Image
    h,w=ims[0].shape[:2];r=-(-len(ims)//cols);S=np.full((h*r,w*cols,3),255,np.uint8)
    for i,a in enumerate(ims):S[(i//cols)*h:(i//cols+1)*h,(i%cols)*w:(i%cols+1)*w]=a[...,:3]
    Image.fromarray(S).save(file)
