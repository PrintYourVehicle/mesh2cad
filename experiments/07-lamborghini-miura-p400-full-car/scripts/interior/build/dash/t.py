from pad import *
print(RIM[-1],LIP[-1]);c=build(0);X,Tri,*_=limit(c);m=trimesh.Trimesh(X,Tri,process=False)
ploc(0,'t.png',[(m,'b-'),(DRV,'r.-')],[((0,-400,0),(0,1,0)),((0,-260,0),(0,1,0)),((0,-330,0),(0,1,0)),((0,-248,0),(0,1,0))],(0,2))
P=np.array(c.P);k=P[:,1]>-262;print(P[k].round(1).tolist())
