from dk import *
import glob
C=dict(leather=(.42,.40,.40),chrome=(.85,.87,.9),metal=(.75,.75,.78),plastic=(.25,.25,.27),dial=(.9,.9,.85),needle=(.9,.3,.1))
M=[]
for d in sorted(glob.glob(f'{ROOT}/parts/dash/*')):
    k=os.path.basename(d);q=json.load(open(d+'/qa.json'));s=glob.glob(d+'/*_solid.json');X,T,*_=limit(json.load(open(s[0] if s else f'{d}/{k}.json')),3);M.append((X,T,C[q['material']]))
r=[[ras.render(M,(-.1,1,.45),(1300,560)),ras.render(M,(0,1,-.25),(1300,560))],[ras.render(M,(.1,1,.6),(1300,620),crop=((400,-400,560),620)),ras.render(M,(.35,1,.35),(1300,620),crop=((620,-380,540),330))],[ras.render(M,(0,0,1),(1300,560)),ras.render(M,(-.6,.8,.5),(1300,560),crop=((-430,-420,540),700))]]
ras.tile(r).save('asm.png')
