"""Mesh, quad cage, NURBS faces, zebra stripes: one picture, plus the skin on its own as STEP and the fit numbers."""
from skin_view import *
from PIL import Image,ImageDraw,ImageFont
from build123d import import_brep,export_step,import_step
V=[(1,-1.25,.42),(-1,1.25,.42)];ims=[]
sk=import_brep(W+'/outer.brep');export_step(sk,OUT+'/cad/peel_p50_outer_skin.step');r=import_step(OUT+'/cad/peel_p50_outer_skin.step');print('skin faces',len(r.faces()),'solids',len(r.solids()),r.is_valid)
b=[obj(n) for n in BODY];c=json.load(open(W+'/skin2.json'));P=np.array(c['P']);k0=[k for k in c if k!='P'];print(k0);Q=np.array(c[[k for k in('Q','F','quads','faces') if k in c][0]]);d=np.load(W+'/skin2.npz');X,T=d['X'],d['T'];nn=trimesh.Trimesh(X,T,process=False).vertex_normals
import colorsys
def sc():return Scene((1250,980))
for v in V:
    s=sc();[s.add(m.vertices,m.faces,(.80,.82,.85),edges=True,feat=180) for m in b];ims.append(s.shot(v,zoom=1.32))
for v in V:
    s=sc();s.add(P,np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]),(.93,.90,.80),feat=180);s.lines([P[[a,b_]] for q in Q for a,b_ in zip(q,np.roll(q,-1)) if a<b_ or True],(.15,.2,.3),1.6);ims.append(s.shot(v,zoom=1.32))
for v in V:
    s=sc()
    for i,f in enumerate(r.faces()):
        a,t=f.tessellate(.2,.08);a=np.array([tuple(x) for x in a]);s.add(a,np.array(t),colorsys.hsv_to_rgb((i*.381966)%1,.42,.93),feat=180)
    ims.append(s.shot(v,zoom=1.32))
for v in V:s=sc();zebra(s,X,T,nn,v,8);ims.append(s.shot(v,zoom=1.32))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34);S=Image.new('RGB',(5000,2100),'white');D=ImageDraw.Draw(S)
for j,t in enumerate(('1  The game mesh','2  Quad cage, %d quads'%len(Q),'3  NURBS skin, %d faces'%len(r.faces()),'4  Zebra stripes')):
    D.text((j*1250+40,22),t,font=F,fill=(20,30,40))
    for k in(0,1):S.paste(Image.fromarray(ims[2*j+k][...,:3]),(j*1250,90+k*1000))
S.resize((3000,1260),Image.LANCZOS).save(W+'/r/stages.png')
