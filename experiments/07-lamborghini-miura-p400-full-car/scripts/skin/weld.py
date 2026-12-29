"""weld the nose centre line (station 0 below the body line had a twin 0-3 mm across, i.e. an open slit); usage: weld.py in out"""
import json,sys,numpy as np
c=json.load(open(sys.argv[1]));P=np.array(c['P']);h=c['half'];m=np.array(c['mir']);on=(m==np.arange(h))|np.array([k[0]=='b' and k[1]==0 for k in c['keys']])
new=np.arange(h);ext=[];old2=np.arange(len(P))
for i in range(h):
    if on[i]: P[i,0]=0;old2[m[i]]=i
    else: new[i]=h+len(ext);old2[m[i]]=new[i];ext.append(P[m[i]])
c['F']=[[int(old2[v]) for v in q] for q in c['F']];c['P']=np.vstack([P[:h],ext]).tolist();c['mir']=new.tolist();json.dump(c,open(sys.argv[2],'w'));print('welded',int(on.sum()-(m==np.arange(h)).sum()),'points',len(c['P']))
