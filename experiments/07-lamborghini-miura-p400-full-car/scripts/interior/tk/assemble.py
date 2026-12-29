"""All finished parts -> one named, coloured STEP assembly of solids and one .blend with every cage as a live SubD Form.
usage: assemble.py step|blend OUT"""
import sys,os,glob,json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAL=dict(leather=(.30,.27,.25),leather2=(.55,.33,.18),carpet=(.24,.25,.28),fabric=(.72,.68,.60),chrome=(.80,.82,.85),metal=(.45,.47,.50),plastic=(.13,.13,.14),wood=(.50,.27,.12),rubber=(.10,.10,.10),dial=(.05,.06,.08),needle=(.95,.35,.10),belt=(.18,.20,.26),mirror=(.65,.72,.80))
P=[]
for q in sorted(glob.glob(f'{ROOT}/parts/*/*/qa.json')):
    D=os.path.dirname(q);k=os.path.basename(D);j=json.load(open(q));s=[os.path.basename(f)[:-5] for f in glob.glob(f'{D}/*_solid.json')];assert len(s)<2,(k,s)
    P.append(dict(name=j['name'],group=j['group'],key=k,D=D,solid=s[0] if s else k,col=PAL[j['material']],mat=j['material']))
if sys.argv[1]=='step':
    from OCP.TDocStd import TDocStd_Document
    from OCP.TCollection import TCollection_ExtendedString as ES
    from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorSurf
    from OCP.TDataStd import TDataStd_Name
    from OCP.Quantity import Quantity_Color,Quantity_TOC_sRGB
    from OCP.STEPCAFControl import STEPCAFControl_Writer
    from OCP.STEPControl import STEPControl_AsIs
    from OCP.Interface import Interface_Static
    from OCP.TopoDS import TopoDS_Shape
    from OCP.TopLoc import TopLoc_Location
    from OCP.BRep import BRep_Builder
    from OCP.BinTools import BinTools
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_SOLID,TopAbs_COMPOUND
    doc=TDocStd_Document(ES('x'));T=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());C=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    nm=lambda l,s:TDataStd_Name.Set_s(l,ES(s));root=T.NewShape();nm(root,'Miura P400 interior');grp={}
    for p in P:
        if p['group'] not in grp:g=T.NewShape();nm(g,p['group']);nm(T.AddComponent(root,g,TopLoc_Location()),p['group']);grp[p['group']]=g
        s=TopoDS_Shape();BinTools.Read_s(s,f"{ROOT}/brep/{p['solid']}.brep");l=T.AddShape(s,False);nm(l,p['name']);q=Quantity_Color(*p['col'],Quantity_TOC_sRGB);C.SetColor(l,q,XCAFDoc_ColorSurf);e=TopExp_Explorer(s,TopAbs_SOLID)
        while s.ShapeType()==TopAbs_COMPOUND and e.More():C.SetColor(T.AddSubShape(l,e.Current()),q,XCAFDoc_ColorSurf);e.Next()   # several pieces: colour each
        nm(T.AddComponent(grp[p['group']],l,TopLoc_Location()),p['name'])
    T.UpdateAssemblies();Interface_Static.SetCVal_s('write.step.unit','MM');Interface_Static.SetIVal_s('write.surfacecurve.mode',0);w=STEPCAFControl_Writer();w.SetColorMode(True);w.SetNameMode(True);w.Transfer(doc,STEPControl_AsIs);w.Write(sys.argv[2])
else:
    import bpy,numpy as np
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;u=sc.unit_settings;u.system='METRIC';u.scale_length=.001;u.length_unit='MILLIMETERS';mats={};cols={}
    for p in P:
        c=json.load(open(f"{p['D']}/{p['key']}.json"));me=bpy.data.meshes.new(p['name']);me.from_pydata(c['P'],[],c['F']);me.update();ix={tuple(sorted(e.vertices)):e.index for e in me.edges}
        a=me.attributes.new('crease_edge','FLOAT','EDGE');v=np.zeros(len(me.edges))
        for e,s in zip(c['crease'],c['crease_s']):v[ix[tuple(sorted(e))]]=min(1,(min(s,10)/10)**.5)
        a.data.foreach_set('value',v);a=me.attributes.new('crease_vert','FLOAT','POINT');v=np.zeros(len(me.vertices));v[c['corners']]=1;a.data.foreach_set('value',v);me.shade_smooth()
        if p['mat'] not in mats:
            m=mats[p['mat']]=bpy.data.materials.new(p['mat']);m.diffuse_color=(*[x**2.2 for x in p['col']],1);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Metallic'].default_value=1. if p['mat'] in('chrome','mirror') else 0.;b.inputs['Roughness'].default_value={'chrome':.15,'mirror':.05,'wood':.3,'metal':.4,'plastic':.4}.get(p['mat'],.65)
        me.materials.append(mats[p['mat']]);o=bpy.data.objects.new(p['name'],me)
        if p['group'] not in cols:cols[p['group']]=bpy.data.collections.new(p['group']);sc.collection.children.link(cols[p['group']])
        cols[p['group']].objects.link(o);d=o.modifiers.new('Subdivision','SUBSURF');d.subdivision_type='CATMULL_CLARK';d.levels=2;d.render_levels=3;d.boundary_smooth='ALL';d.use_creases=True;d.use_limit_surface=True;d.quality=6
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2],compress=False)
print(len(P),'parts')
