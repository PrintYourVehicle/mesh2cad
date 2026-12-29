from pad import *
N0='Closed solid, 8 mm thick padded slab: game mesh is an open skin with a fake folded lip. Bulge is one surface with the pad (game: loose shell stuck through it). Fold where the ramp meets the flat is softened towards the outer end, so p99 is about 1.5-2 mm there (12-gon-like coarse game facets). '
def tgt(p):
    m=trimesh.util.concatenate([PASm if p else DRV,flip(load('dashPad_a.blkleather_mgl',pieces=[2])) if p else load('dashPad_a.blkleather_mgl',pieces=[3])])
    c=m.triangles_center;ok=(c[:,2]>573)&(m.face_normals[:,2]>-.35)&~((c[:,2]<577)&(dlip(c[:,:2])>4))&((tn(c[:,:2])[1]>0))
    m.update_faces(ok);m.remove_unreferenced_vertices();return m
def topdev(c,t):
    X,Tri,*_=limit(c);S=trimesh.Trimesh(X,Tri,process=False);S.update_faces(S.face_normals[:,2]>.3);k=S.triangles_center;S.update_faces(abs(k[:,0])>112)
    p,_i=trimesh.sample.sample_surface(S,20000,seed=1);d=trimesh.proximity.closest_point(t,p)[1];return np.percentile(d,[50,95,99,100]).round(2).tolist(),p[d.argmax()].round().tolist()
if __name__=='__main__':
    for p in map(int,sys.argv[1:]):
        c=build(p);t=tgt(p)
        if p:c.P=[[-a,b,z] for a,b,z in c.P];c.F=[f[::-1] for f in c.F];t=flip(t)
        s=-1 if p else 1;d=topdev(c,t);print('top skin only p50/95/99/max',d);N1=f'Top skin alone (visible side) to game mesh: p50/p95/p99/max {d[0]} mm; the listed surface_to_mesh also counts the added underside. '
        save(c,'dash',target=t,material='leather',notes=N0+N1+('Recess floor is 4.4 mm below the pad with a crisp foot line and rounded shoulder.' if p else ''),views=((-.3*s,.9,.7),(0,0,1),(.6*s,.7,.35)))
