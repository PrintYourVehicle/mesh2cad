import os,glob,shutil,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import compose as C
from PIL import Image
H,O=C.H,C.O
for d in('4_interior','5_interior_mesh_to_nurbs','6_interior_exploded'): os.makedirs(O+d,exist_ok=True)
S=[('1tri','1 · Game mesh','triangles'),('2cage','2 · Quad cage','pink = creased edges'),('3nurbs','3 · Smooth surface','lines = NURBS face edges'),('4car','4 · Finished','with materials')]
for k,(v,t,s) in enumerate((('whole','Whole interior','45,316 triangles became 177 parts with 41,372 quads, one NURBS face per quad in the STEP files. Roof lining and driver door hidden.'),('dash','Dash','Same camera in all four.'),('wheel','Steering wheel and gauges','Same camera in all four. The dials and rim no longer show flat facets.'),('console','Console and gear lever','Same camera in all four.'),('seats','Seats','Same camera in all four. The rebuilt pleats are fuller than in the game mesh.'),('door','Door card','Same camera in all four.')),1):
    C.sheet(f'5_interior_mesh_to_nurbs/{k:02d}_{v}_stages',[(f'ic_{v}_{a}',b,c) for a,b,c in S],2,t+': triangles to quads to NURBS',s)
n=0
for f in sorted(glob.glob(H+'fr/i[bzx]_*.png')):
    b=os.path.basename(f)[:-4];p,r=b.split('_',1);d={'ib':'4_interior/','iz':'4_interior/zebra_','ix':'6_interior_exploded/'}[p];Image.open(f).convert('RGB').save(O+d+r+'.jpg',quality=94,subsampling=0);n+=1
F=sorted(glob.glob(O+'4_interior/[0-9]*.jpg'))+sorted(glob.glob(O+'6_*/*.jpg'))+sorted(glob.glob(O+'4_interior/z*.jpg'));w,h,g=768,480,8;r=-(-len(F)//4);Z=Image.new('RGB',(4*w+5*g,r*h+(r+1)*g),(17,18,22))
for k,f in enumerate(F): Z.paste(Image.open(f).resize((w,h),Image.LANCZOS),(g+k%4*(w+g),g+k//4*(h+g)))
Z.save(O+'interior_overview.jpg',quality=90);print(n,len(F))
