from itk import *
import json as J
C=load('doorCardLF_a.chrome',pieces=[0]);X,T,L=cage_lines(Cage.of(J.load(open('trim.json'))),3)
r=[]
for d in[(-.8,-.9,.3),(-.8,.9,.7)]:
    k=dict(crop=((620,640,780),260));r.append([ras.render([(C.vertices,C.faces,(.8,.65,.45))],d,(640,560),**k),ras.render([(X,T,(.75,.76,.8))],d,(640,560),lines=L,**k),ras.render([(X,T,(.75,.76,.8))],d,(640,560),mode='zebra',**k)])
ras.tile(r).save('ht.png')
