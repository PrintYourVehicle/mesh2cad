from itk import *
import glob
C=dict(leather=(.42,.42,.46),chrome=(.85,.87,.92),metal=(.65,.65,.6),plastic=(.3,.45,.6),wood=(.7,.45,.25),rubber=(.55,.3,.3))
M=[]
for d in sorted(glob.glob(ROOT+'/parts/console/*/')):
    k=os.path.basename(d[:-1]);q=json.load(open(d+'qa.json'));s=glob.glob(d+'*_solid.json');X,T,*_=limit(json.load(open(s[0] if s else d+k+'.json')),3);M.append((X,T,C[q['material']]))
print(len(M))
R=lambda d,c,w:ras.render(M,d,(760,600),crop=(c,w))
ras.tile([[R((-.7,-.9,.6),(0,0,370),1300),R((.7,.9,.6),(0,0,370),1300),R((.75,-.6,.6),(0,0,370),1300)],
[R((-.4,.7,.7),(0,-150,275),330),R((.6,.5,.7),(60,-150,275),260),R((0,0,1),(0,-100,265),420)],
[R((-.4,-.8,.5),(0,420,320),330),R((-.6,.6,.6),(110,280,285),330),R((-.8,-.4,.5),(-120,100,285),200)],
[R((-.8,-.4,.3),(-125,-330,300),170),R((.8,.4,.4),(125,-285,285),170),R((.8,.3,.4),(-110,95,275),170)]]).save('out/asm.png')
