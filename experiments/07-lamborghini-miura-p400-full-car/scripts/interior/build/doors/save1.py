from common import *
import json as J,sys
m=load('doorCardLF_a.blkleather_bump_mgl',pieces=[0]);c=m.triangles_center;n=m.face_normals
inE=np.array([EP.buffer(1).contains(Point(*p[1:])) for p in c])
wall=(np.abs(n[:,0])<.35)&(np.minimum(outer_d(c[:,1:],np.vstack([bottom,rear[1:]])),np.minimum(np.abs(c[:,1]+479),99))<6)
t1=m.copy();t1.update_faces(~inE&~wall);t1.remove_unreferenced_vertices();t2=m.copy();t2.update_faces(inE);t2.remove_unreferenced_vertices()
v=((-1,0,0),(-.8,.9,.5),(-.8,-.9,.3))
if 'card' in sys.argv:save(Cage.of(J.load(open('card.json'))),'doors',target=t1,solid=3.,mirror_copy=True,material='leather',views=v,notes='Boss round the crank is a shallow round DISH in the source mesh (about 5 mm recessed), concentric with the crank here (source is a 4 mm lopsided polygon). Opening front edge made a true circle R98.5 about the crank axis; lower front corner moves about 14 mm from the mesh. Fake rolled edge on front/rear/bottom dropped; solid adds 3 mm.')
if 'rib' in sys.argv:save(Cage.of(J.load(open('rib.json'))),'doors',target=t2,solid=2.5,mirror_copy=True,material='leather2',views=v,notes='11 flutes, exactly parallel, pitch 39.77 mm; in the mesh they fan by about 7 degrees in total. The 12th, faded flute that runs out in the lower front corner is left out.')
