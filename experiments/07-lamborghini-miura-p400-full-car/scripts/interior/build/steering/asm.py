from fr import *
import glob
col=dict(wood=(.45,.25,.13),chrome=(.8,.8,.82),plastic=(.2,.2,.22),leather=(.3,.28,.27),metal=(.6,.6,.62),rubber=(.15,.15,.15))
K=[]
for d in sorted(glob.glob('/root/work/parts/steering/*/')):
    n=d.rstrip('/').split('/')[-1];q=json.load(open(d+'qa.json'));c=json.load(open(d+n+'.json'));X,T,*_=limit(c,3);K.append((X,T,col[q['material']],n))
P=[k[:3] for k in K if 'pedal' in k[3] or 'foot' in k[3]];S=[k[:3] for k in K if not('pedal' in k[3] or 'foot' in k[3])]
ras.tile([[ras.render(S,v,(800,700)) for v in((-.35,1,.45),(.7,-.8,.4),(1,.2,.1))],[ras.render(S,ax,(800,700),up=y),ras.render(S,ax+.6*x-.4*y,(800,700),up=y,crop=(W([0,0,0]),130)),ras.render(S,-ax+.7*x+.2*y,(800,700),up=y,crop=(W([120,20,0]),130))],[ras.render(P,v,(800,700),crop=((335,-590,185),260)) for v in((-.3,1,.25),(-.6,-.8,.3))]+[ras.render(P,(-.3,1,.25),(800,700),crop=((313,-585,255),75))]]).save('asm.png')
