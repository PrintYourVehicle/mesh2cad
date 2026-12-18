#!/usr/bin/env python3
"""One STEP file with every panel's NURBS sheet (or 3 mm solid) as a separate, named product of an assembly.
usage: assemble_step.py out.step suffix name1 name2 ...   (suffix: NURBS_surface or 3mm_solid)"""
import sys
from OCP.STEPControl import STEPControl_Reader, STEPControl_AsIs
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.XCAFApp import XCAFApp_Application
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.IFSelect import IFSelect_RetDone
OUT, SUF, names = sys.argv[1], sys.argv[2], sys.argv[3:]
app = XCAFApp_Application.GetApplication_s(); doc = TDocStd_Document(TCollection_ExtendedString('MDTV-XCAF'))
app.InitDocument(doc); st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
asm = st.NewShape(); TDataStd_Name.Set_s(asm, TCollection_ExtendedString('Miura P400 body'))
for n in names:
    r = STEPControl_Reader()
    if r.ReadFile(f'/home/claude/v9/out/{n}_{SUF}.step') != IFSelect_RetDone: raise SystemExit('cannot read ' + n)
    r.TransferRoots(); shp = r.OneShape()
    lab = st.AddShape(shp, False); TDataStd_Name.Set_s(lab, TCollection_ExtendedString(n))
    st.AddComponent(asm, lab, shp.Location()); print('added', n)
st.UpdateAssemblies()
w = STEPCAFControl_Writer(); w.SetNameMode(True); w.Transfer(doc, STEPControl_AsIs); w.Write(OUT); print('wrote', OUT)
