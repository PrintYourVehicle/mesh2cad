"""rear_frame: the rail's front inner corner had crossed control rows (the sheet folded over itself); spread them, heights from the game mesh. Left and right."""
import json,numpy as np,trimesh
f='sec_before_join/rear_frame.json';c=json.load(open(f));P=np.array(c['P']);m=trimesh.load('targets/rear_clam.obj',process=False,force='mesh')
new={5:(588,856),6:(569.5,857),9:(589,874),10:(570.5,878),13:(596,896),14:(587.5,896)}
for i,(x,y) in new.items():
    l,_,_=m.ray.intersects_location([[x,y,1000]],[[0,0,-1]],multiple_hits=True);z=l[:,2].max();o=P[i]*[-1,1,1];j=int(np.linalg.norm(P-o,axis=1).argmin());print(i,P[i].round(1),'->',(x,y,round(z,1)),'mirror',j,np.linalg.norm(P[j]-o).round(2));P[i]=(x,y,z);P[j]=(-x,y,z)
c['P']=P.tolist();json.dump(c,open(f,'w'))
# rear_face: the bevel's middle control row crossed its inner row beside the tail light, and the strip's lower end ran past its own corner
f='sec_before_join/rear_face.json';c=json.load(open(f));P=np.array(c['P'])
for i,p in {73:(P[72]+P[74])/2,79:(P[78]+P[80])/2,76:(P[75]+P[77])/2,70:P[70]*.5+(P[69]+P[71])/4}.items():
    j=int(np.linalg.norm(P-P[i]*[-1,1,1],axis=1).argmin());print(i,P[i].round(1),'->',np.round(p,1),'mirror',j);P[i]=p;P[j]=np.array(p)*[-1,1,1]
c['P']=P.tolist();json.dump(c,open(f,'w'))
# rear_frame: the corner where the rear crest meets the tail edge sat 1.5 mm below the tail edge's line; put it on that line
f='sec_before_join/rear_frame.json';c=json.load(open(f));P=np.array(c['P'])
for i in np.where(np.linalg.norm(np.abs(P)*[1,0,0]+P*[0,1,1]-[556,2163,554.2],axis=1)<.6)[0]: print(i,P[i].round(2));P[i]=(np.sign(P[i][0])*555.95,2164.5,554.31)
c['P']=P.tolist();json.dump(c,open(f,'w'))
