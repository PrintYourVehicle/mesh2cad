from v import *
import glob
S=[]
col=dict(carpet=(.75,.62,.42),leather=(.35,.35,.4),fabric=(.85,.8,.7),chrome=(.85,.88,.92),metal=(.6,.62,.66),rubber=(.2,.2,.22),plastic=(.25,.25,.28),mirror=(.7,.85,.95))
for d in sorted(glob.glob('/root/work/parts/trim/*')):
    k=os.path.basename(d);q=json.load(open(d+'/qa.json'));c=json.load(open(f'{d}/{k}.json'));X,T,*_=limit(c,2);S.append((X,T,col[q['material']]))
r=[ras.render(S,v,(950,700),two_sided_tint=True) for v in((-.7,-.9,.6),(-.45,1,.6),(0,-.8,-.9),(-1,.1,.15))]
ras.tile([r[:2],r[2:]]).save('all.png')
