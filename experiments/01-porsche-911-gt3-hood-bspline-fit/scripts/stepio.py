"""Minimal STEP AP214 writer for (trimmed) B-spline surface faces as an open shell."""
import numpy as np
class W:
    def __init__(s): s.L=[]; 
    def add(s,txt): s.L.append(txt); return '#%d'%len(s.L)
    def pt(s,p): return s.add("CARTESIAN_POINT('',(%s))"%','.join('%.6f'%v for v in p))
    def knots(s,t,k):
        u,mult=np.unique(np.round(t,9),return_counts=True); return u,mult
    def bcurve(s,P,t,k):
        ids=[s.pt(p) for p in P]; u,mlt=s.knots(t,k)
        return s.add("B_SPLINE_CURVE_WITH_KNOTS('',%d,(%s),.UNSPECIFIED.,.F.,.F.,(%s),(%s),.UNSPECIFIED.)"%(k,','.join(ids),','.join(map(str,mlt)),','.join('%.9f'%x for x in u)))
    def bsurf(s,P,tu,tv,ku,kv):
        rows=['('+','.join(s.pt(p) for p in row)+')' for row in P]
        uu,mu=s.knots(tu,ku); vv,mv=s.knots(tv,kv)
        return s.add("B_SPLINE_SURFACE_WITH_KNOTS('',%d,%d,(%s),.UNSPECIFIED.,.F.,.F.,.F.,(%s),(%s),(%s),(%s),.UNSPECIFIED.)"%(ku,kv,','.join(rows),','.join(map(str,mu)),','.join(map(str,mv)),','.join('%.9f'%x for x in uu),','.join('%.9f'%x for x in vv)))
    def vertex(s,p): return s.add("VERTEX_POINT('',%s)"%s.pt(p))
    def edge(s,cid,va,vb): return s.add("EDGE_CURVE('',%s,%s,%s,.T.)"%(va,vb,cid))
    def face(s,surf,loops,same=True):
        """loops: list of list of (curve_id, v_start_id, v_end_id, orientation bool) or (edge_id, orientation)"""
        bounds=[]
        for i,lp in enumerate(loops):
            oes=[]
            for it in lp:
                if len(it)==4:
                    cid,va,vb,ori=it; ec=s.add("EDGE_CURVE('',%s,%s,%s,.T.)"%(va,vb,cid))
                else: ec,ori=it
                oes.append(s.add("ORIENTED_EDGE('',*,*,%s,%s)"%(ec,'.T.' if ori else '.F.')))
            el=s.add("EDGE_LOOP('',(%s))"%','.join(oes))
            bounds.append(s.add("%s('',%s,.T.)"%('FACE_OUTER_BOUND' if i==0 else 'FACE_BOUND',el)))
        return s.add("ADVANCED_FACE('',(%s),%s,%s)"%(','.join(bounds),surf,'.T.' if same else '.F.'))
    def write(s,path,faces,name='hood',solid=False):
        if solid:   # closed shell -> manifold solid B-rep
            sh=s.add("CLOSED_SHELL('',(%s))"%','.join(faces))
            sbsm=s.add("MANIFOLD_SOLID_BREP('%s',%s)"%(name,sh))
        else:
            sh=s.add("OPEN_SHELL('',(%s))"%','.join(faces))
            sbsm=s.add("SHELL_BASED_SURFACE_MODEL('',(%s))"%sh)
        ctx=s.add("( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#UNC)) GLOBAL_UNIT_ASSIGNED_CONTEXT((#MM,#RAD,#SR)) REPRESENTATION_CONTEXT('',''))")
        mm=s.add("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )")
        rad=s.add("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )")
        sr=s.add("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )")
        unc=s.add("UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-03),%s,'distance_accuracy_value','')"%mm)
        s.L[int(ctx[1:])-1]=s.L[int(ctx[1:])-1].replace('#UNC',unc).replace('#MM',mm).replace('#RAD',rad).replace('#SR',sr)
        ax=s.add("AXIS2_PLACEMENT_3D('',%s,%s,%s)"%(s.pt([0,0,0]),s.add("DIRECTION('',(0.,0.,1.))"),s.add("DIRECTION('',(1.,0.,0.))")))
        rep=s.add("%s('%s',(%s,%s),%s)"%('ADVANCED_BREP_SHAPE_REPRESENTATION' if solid else 'MANIFOLD_SURFACE_SHAPE_REPRESENTATION',name,ax,sbsm,ctx))
        appctx=s.add("APPLICATION_CONTEXT('automotive_design')")
        s.add("APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,%s)"%appctx)
        pc=s.add("PRODUCT_CONTEXT('',%s,'mechanical')"%appctx)
        prod=s.add("PRODUCT('%s','%s','',(%s))"%(name,name,pc))
        pdf=s.add("PRODUCT_DEFINITION_FORMATION('','',%s)"%prod)
        pdc=s.add("PRODUCT_DEFINITION_CONTEXT('part definition',%s,'design')"%appctx)
        pd=s.add("PRODUCT_DEFINITION('design','',%s,%s)"%(pdf,pdc))
        pds=s.add("PRODUCT_DEFINITION_SHAPE('','',%s)"%pd)
        s.add("SHAPE_DEFINITION_REPRESENTATION(%s,%s)"%(pds,rep))
        hdr="ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('hood NURBS reconstruction'),'2;1');\nFILE_NAME('%s.stp','2026-12-11T00:00:00',(''),(''),'sc2cad','sc2cad','');\nFILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n"%name
        with open(path,'w') as f:
            f.write(hdr); f.write(''.join('#%d=%s;\n'%(i+1,l) for i,l in enumerate(s.L))); f.write('ENDSEC;\nEND-ISO-10303-21;\n')
def hf_control_net(f):
    """height field HF -> 3D control net (x=greville u, y=C, z=greville v): exact parametric form"""
    k=f.k; gx=np.array([f.tx[i+1:i+k+1].mean() for i in range(f.nx)]); gz=np.array([f.tz[j+1:j+k+1].mean() for j in range(f.nz)])
    X,Z=np.meshgrid(gx,gz,indexing='ij'); return np.stack([X,f.C,Z],-1)
def untrimmed_face(w,P,tu,tv,k=3):
    """face bounded by its 4 iso boundary curves"""
    s=w.bsurf(P,tu,tv,k,k)
    c=[w.bcurve(P[:,0],tu,k), w.bcurve(P[-1,:],tv,k), w.bcurve(P[:,-1],tu,k), w.bcurve(P[0,:],tv,k)]
    # corners
    v00=w.vertex(P[0,0]);v10=w.vertex(P[-1,0]);v11=w.vertex(P[-1,-1]);v01=w.vertex(P[0,-1])
    # loop: (u=0..1 at v=0) P[:,0]: v00->v10 ; P[-1,:]: v10->v11 ; P[:,-1] v01->v11 reversed ; P[0,:] v00->v01 reversed
    loop=[(c[0],v00,v10,True),(c[1],v10,v11,True),(c[2],v01,v11,False),(c[3],v00,v01,False)]
    return w.face(s,[loop])
