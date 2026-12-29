"""take the refit front corner (mfit_D.py) and keep the rest of the skin exactly as it was; fades over y -1500 .. -1100"""
import json,numpy as np
a=json.load(open('out/skin7w.json'));b=json.load(open('out/skin7D.json'));A,B=np.array(a['P']),np.array(b['P']);t=np.clip((-1100-A[:,1])/400,0,1);w=(t**3*(10-15*t+6*t*t))[:,None]
print('moved up to',np.linalg.norm(B-A,axis=1).max().round(2),'mm; at y>-1100 (dropped)',np.linalg.norm(B-A,axis=1)[A[:,1]>-1100].max().round(2));a['P']=(A+w*(B-A)).tolist();json.dump(a,open('out/skin8.json','w'))
