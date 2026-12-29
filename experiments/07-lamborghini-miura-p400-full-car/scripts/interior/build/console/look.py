from itk import *
import glob
for f in sorted(glob.glob(SRC+'/CenterConsole*.obj')+glob.glob(SRC+'/shifter*.obj')+glob.glob(SRC+'/handBrake*.obj')):
    n=os.path.basename(f)[:-4];print('##',n);describe(load(n))
L='CenterConsoleStructure_a.blkleather_mgl'
s=sorted(load(L).split(only_watertight=False),key=lambda q:-q.area)
cols=[(.8,.8,.8),(.9,.5,.4),(.4,.8,.5),(.4,.5,.9),(.9,.8,.3),(.8,.4,.8)]
M=[(q.vertices,q.faces,cols[i%6]) for i,q in enumerate(s)]
rows=[[ras.render(M,d,(900,700),two_sided_tint=True) for d in r] for r in [[(-.7,-.9,.6),(.7,.9,.6)],[(0,0,1),(1,0,0.001)],[(.6,-.9,-.3),(0,1,.3)]]]
ras.tile(rows).save('look.png')
