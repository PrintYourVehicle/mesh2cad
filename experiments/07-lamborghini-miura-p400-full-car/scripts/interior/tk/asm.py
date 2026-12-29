"""Load finished parts and render them together."""
from itk import *
import glob,pickle
PAL=dict(leather=(.30,.27,.25),leather2=(.55,.33,.18),carpet=(.24,.25,.28),fabric=(.72,.68,.60),chrome=(.80,.82,.85),metal=(.45,.47,.50),plastic=(.13,.13,.14),wood=(.50,.27,.12),rubber=(.10,.10,.10),dial=(.05,.06,.08),needle=(.95,.35,.10),belt=(.18,.20,.26),mirror=(.65,.72,.80))
def parts(groups=None,level=3):
    r=[]
    for q in sorted(glob.glob(f'{ROOT}/parts/*/*/qa.json')):
        D=os.path.dirname(q);g,k=D.split('/')[-2:]
        if groups and g not in groups:continue
        j=json.load(open(q));f=f'{D}/{k}.json';h=f'{ROOT}/cache/{g}_{k}_{level}.pkl';os.makedirs(f'{ROOT}/cache',exist_ok=True)
        if os.path.exists(h) and os.path.getmtime(h)>os.path.getmtime(f):X,T,L=pickle.load(open(h,'rb'))
        else:X,T,L=cage_lines(json.load(open(f)),level);pickle.dump((X,T,L),open(h,'wb'))
        r.append(dict(group=g,key=k,qa=j,X=X,T=T,L=L,col=PAL.get(j.get('material'),(.6,.6,.6))))
    return r
