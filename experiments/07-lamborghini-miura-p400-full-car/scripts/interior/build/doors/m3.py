from itk import *
A=load('doorCardLF_a.blkleather_bump_mgl',pieces=[0]);V=A.vertices
c=np.array([-175.66,391.59]);D=V[:,1:]-c;r=np.hypot(*D.T);a=np.degrees(np.arctan2(D[:,1],D[:,0]))%360
def fc(p):
    s=np.linalg.lstsq(np.c_[2*p,np.ones(len(p))],(p**2).sum(1),rcond=None)[0];R=np.sqrt(s[2]+s[0]**2+s[1]**2);e=np.hypot(*(p-s[:2]).T)-R;return s[:2].round(1),round(R,1),abs(e).max().round(2)
bins={}
# order points per angular spoke
sp=collections.defaultdict(list)
for i in np.where((a>60)&(a<316)&(r<146)&(r>70))[0]:sp[round(a[i]/10.7)].append(i)
for k in sorted(sp):sp[k]=sorted(sp[k],key=lambda i:r[i])
for j in range(7):
    p=np.array([V[s[j],1:] for k,s in sp.items() if len(s)>j]);print(j,len(p),fc(p), 'mean x',np.mean([V[s[j],0] for s in sp.values() if len(s)>j]))
# outer spoke set front only
arc=V[((a<70)|(a>330))&(r<98)&(r>80)];print('rib arc floor',fc(arc[:,1:]))
arc=V[((a<30)|(a>335))&(r<110)&(r>103)];print('rib arc top',fc(arc[:,1:]))
s=((a<35)|(a>330))&(r<98)&(r>90);print('arc small',fc(V[s][:,1:]))
