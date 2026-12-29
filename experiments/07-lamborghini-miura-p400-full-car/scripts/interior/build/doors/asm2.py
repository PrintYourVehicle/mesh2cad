from itk import *
import json as J,pickle
M=pickle.load(open('asm.pkl','rb'));X,T,*_=limit(thicken(Cage.of(J.load(open('card.json'))),3.),3);M[0]=(X,T,M[0][2]);X,T,*_=limit(Cage.of(J.load(open('trim.json'))),3);M[2]=(X,T,M[2][2])
X,T,*_=limit(thicken(Cage.of(J.load(open('rib.json'))),2.5),3);M[1]=(X,T,M[1][2])
ras.tile([[ras.render(M,d,(800,600),crop=((690,-475,520),w)) for d,w in[((-1,-.4,.4),80),((-1,0,0),80),((-1,.4,.2),80)]],[ras.render(M,d,(800,600),crop=(c,w)) for c,d,w in[((650,600,730),(-1,-.6,.3),160),((650,600,730),(-.8,.8,.3),160),((690,-90,400),(-1,0,0),180)]]]).save('asmd.png')
