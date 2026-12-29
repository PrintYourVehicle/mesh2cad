"""Read the assembly STEP back (names, colours, validity) and tessellate it for renders.  usage: readback.py asm.step out.pkl"""
import sys,pickle,numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as ES
from OCP.collections import Sequence_TDF_Label as Seq
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ShapeTool,XCAFDoc_ColorSurf,XCAFDoc_ColorGen
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.Quantity import Quantity_Color
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_SOLID,TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
d=TDocStd_Document(ES('r'));r=STEPCAFControl_Reader();r.SetNameMode(True);r.SetColorMode(True);r.ReadFile(sys.argv[1]);r.Transfer(d);T=XCAFDoc_DocumentTool.ShapeTool_s(d.Main());C=XCAFDoc_DocumentTool.ColorTool_s(d.Main());out=[]
def name(l):
    n=TDataStd_Name();return n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),n) else ''
def walk(l,g):
    if XCAFDoc_ShapeTool.IsAssembly_s(l):
        q=Seq();XCAFDoc_ShapeTool.GetComponents_s(l,q)
        for i in range(1,q.Length()+1):
            t=TDF_Label();XCAFDoc_ShapeTool.GetReferredShape_s(q.Value(i),t);walk(t,name(l))
        return
    s=XCAFDoc_ShapeTool.GetShape_s(l);c=Quantity_Color();ok=type(C).GetColor_s(l,XCAFDoc_ColorSurf,c) or type(C).GetColor_s(l,XCAFDoc_ColorGen,c)
    if not ok:
        q=Seq();XCAFDoc_ShapeTool.GetSubShapes_s(l,q);ok=q.Length()>0 and type(C).GetColor_s(q.Value(1),XCAFDoc_ColorSurf,c)
    BRepMesh_IncrementalMesh(s,.25,False,.2,True);V=[];F=[];n=0;e=TopExp_Explorer(s,TopAbs_FACE)
    while e.More():
        f=TopoDS.Face(e.Current());L=TopLoc_Location();t=BRep_Tool.Triangulation_s(f,L);k=t.NbNodes();V.append([(p.X(),p.Y(),p.Z()) for p in(t.Node(i) for i in range(1,k+1))]);q=np.array([t.Triangle(i).Get() for i in range(1,t.NbTriangles()+1)])-1+n
        F.append(q[:,::-1] if f.Orientation()==TopAbs_REVERSED else q);n+=k;e.Next()
    ns=0;e=TopExp_Explorer(s,TopAbs_SOLID)
    while e.More():ns+=1;e.Next()
    out.append(dict(name=name(l),group=g,col=(c.Red(),c.Green(),c.Blue()) if ok else None,V=np.vstack(V),F=np.vstack(F),solids=ns,valid=BRepCheck_Analyzer(s).IsValid()))
q=Seq();T.GetFreeShapes(q)
for i in range(1,q.Length()+1):walk(q.Value(i),'')
pickle.dump(out,open(sys.argv[2],'wb'));print(len(out),'parts',sum(o['solids'] for o in out),'solids; not valid:',[o['name'] for o in out if not o['valid']],'no solid:',[o['name'] for o in out if not o['solids']],'no colour:',sum(o['col'] is None for o in out),'triangles',sum(len(o['F']) for o in out))
