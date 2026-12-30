"""Does a motor and its chain fit? Motor hung under plate M2, chain back to the axle sprocket, with the rear wheel at rest and 25 mm up and down. args: chain line x"""
import sys,json,glob,os,numpy as np,trimesh,manifold3d as mf
W='work'
X=float(sys.argv[1]) if len(sys.argv)>1 else -280.;MY,MZ=-100.,180.;PIV=np.array([-5.,179.4]);R1,R2=20.,70.
cy=lambda x0,x1,y,z,r:trimesh.creation.cylinder(r,abs(x1-x0),sections=64,transform=trimesh.transformations.translation_matrix([(x0+x1)/2,y,z])@trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
def run(dz):
    a=dz/570.;b=np.array([564.,127.])-PIV;c,s=np.cos(a),np.sin(a);b=PIV+np.array([c*b[0]-s*b[1],s*b[0]+c*b[1]]);m=np.array([MY,MZ]);th=np.linspace(0,2*np.pi,72,endpoint=False);P=np.vstack([m+(R1+5)*np.c_[np.cos(th),np.sin(th)],b+(R2+5)*np.c_[np.cos(th),np.sin(th)]]);from scipy.spatial import ConvexHull
    h=P[ConvexHull(P).vertices];L=np.linalg.norm(b-m);return trimesh.convex.convex_hull(np.vstack([np.c_[np.full(len(h),x),h] for x in(X-7,X+7)])),L,b
T={'motor':cy(X-22,X-22-135,MY,MZ,55),'shaft and sprocket':cy(X-22,X+9,MY,MZ,24)}
J={os.path.basename(f)[:-4]:trimesh.load(f) for f in glob.glob(W+'/parts/*.stl')};M=lambda m:mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
bad=0
for dz in(0,25,-25):
    c,L,b=run(dz);print(f'wheel {dz:+d} mm: shaft to axle {L:.1f} mm')
    for k,t in ([*T.items()] if dz==0 else [])+[('chain',c)]:
        for n,m in J.items():
            if n in('rear_sprocket','rear_axle') and k=='chain':continue
            if (m.bounds[0]>t.bounds[1]).any() or (m.bounds[1]<t.bounds[0]).any():continue
            if dz and n.startswith(('rear_','wheel_rear')):continue
            m=m.copy();m.merge_vertices();v=(M(m)^M(t)).volume()
            if v>1:bad+=1;print('  CLASH',k,'x',n,round(v),'mm3')
        if k!='chain':print('  ',k,'lowest point',round(t.bounds[0][2]),'mm above the ground')
print('clashes',bad)
