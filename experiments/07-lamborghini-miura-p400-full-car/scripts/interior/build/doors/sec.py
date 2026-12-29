from common import *
C=load('doorCardLF_a.chrome',pieces=[0]);R=load('doorCardLF_a.rubbertrim');np.set_printoptions(suppress=True,linewidth=200)
OL=LineString(np.vstack([TOP]))
def st(P,i,name):
    pass
for y in [-440,-300,-215,-180,-170,-160,-100,100,300,420,480,520,560,600,630,660,680]:
    k=np.argmin(abs(TOP[:,0]-y));p=TOP[k];t=unit(TOP[min(k+3,len(TOP)-1)]-TOP[max(k-3,0)]);nn=np.array([-t[1],t[0]])
    for nm,m in(('trim',C),('seal',R)):
        s=trimesh.intersections.mesh_plane(m,(0,*t),(0,*p)).reshape(-1,3);o=(s[:,1:]-p)@nn;k_=(o>-12)&(o<60);q=np.unique(np.c_[o,s[:,0]][k_].round(1),axis=0)
        if len(q):print(y,nm,q[np.argsort(q[:,0])].tolist())
print('others')
for nm,P in(('bottom',bottom),('rear',REAR)):
    for f in(.02,.2,.5,.8,.97):
        l=LineString(P);p=np.array(l.interpolate(f,normalized=True).coords[0]);q=np.array(l.interpolate(min(f+.02,1),normalized=True).coords[0]);t=unit(q-p);nn=np.array([t[1],-t[0]])
        s=trimesh.intersections.mesh_plane(C,(0,*t),(0,*p)).reshape(-1,3);o=(s[:,1:]-p)@nn;k_=(o>-12)&(o<30);qq=np.unique(np.c_[o,s[:,0]][k_].round(1),axis=0);print(nm,f,p.round(),qq.tolist())
for z in(230,300,400,500):
    s=trimesh.intersections.mesh_plane(C,(0,0,1),(0,0,z)).reshape(-1,3);s=s[s[:,1]<-400];print('front',z,np.unique(s[:,[1,0]].round(1),axis=0).tolist())
