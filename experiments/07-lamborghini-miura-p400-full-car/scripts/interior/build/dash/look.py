from itk import *
import glob
col=[(.8,.65,.4),(.5,.7,.9),(.9,.5,.6),(.5,.85,.6),(.7,.6,.9),(.9,.85,.4),(.6,.6,.6)]
for g in ['dashPad_a.*','dashStructure_a.*','vents_a.*','gaugePod_a.*','gaugeCluster_a.gauge_001','speed_a.*','tach_a.*','glassGaugeCluster*']:
    for i,f in enumerate(sorted(glob.glob(f'{SRC}/{g}.obj'))):
        n=os.path.basename(f)[:-4];print('##',n);m=load(n);describe(m)
P=load('dashPad_a.blkleather_mgl');S=load('dashStructure_a.blkleather_mgl')
for k,m in (('pad',P),('str',S)):
    r=[]
    E=[(m.vertices[e],(.1,.2,.7),.5) for e in m.edges_unique]
    for sg in (1,-1):
        b=((0,-9e3,-9e3),(9e3,9e3,9e3)) if sg>0 else ((-9e3,-9e3,-9e3),(0,9e3,9e3))
        q=m.copy();q.update_faces(((q.triangles_center>=b[0])&(q.triangles_center<=b[1])).all(1));q.remove_unreferenced_vertices()
        E=[(q.vertices[e],(.1,.2,.7),.5) for e in q.edges_unique]
        r.append([ras.render([(q.vertices,q.faces,(.8,.7,.5))],d,(900,520),lines=E,two_sided_tint=True) for d in [(0,0,1),(-.4*sg,.9,.5),(0,1,.05)]])
    ras.tile(r).save(f'l_{k}.png')
