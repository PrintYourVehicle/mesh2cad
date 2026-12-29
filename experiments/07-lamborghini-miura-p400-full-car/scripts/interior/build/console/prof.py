from itk import *
np.set_printoptions(suppress=True,linewidth=200)
def axisfit(m):
    # axis: direction minimizing spread of r on symmetric rings -> use area-weighted normal covariance eigenvector + check
    n=m.face_normals;a=m.area_faces;C=(n*a[:,None]).T@n;w,v=np.linalg.eigh(C);return w/w.sum(),v
def prof(m,ax,label,c=None):
    ax=unit(ax);x=unit(np.cross(ax,(1,0,0) if abs(ax[0])<.9 else (0,1,0)));y=np.cross(ax,x);V=m.vertices
    h=V@ax
    k=np.round(h,1)
    print('##',label,'axis',ax.round(3))
    rows=[]
    for q in np.unique(k):
        P=V[k==q]
        if len(P)>=6:
            u=np.c_[P@x,P@y];s=np.linalg.lstsq(np.c_[2*u,np.ones(len(u))],(u**2).sum(1),rcond=None)[0];cc=s[0]*x+s[1]*y;r=np.hypot(*(u-s[:2]).T);rows.append((q,len(P),r.min().round(2),r.max().round(2),(cc+ax*q).round(1).tolist()))
        else: rows.append((q,len(P)))
    for r in rows:print(r)
def do(n,i,ax=None):
    m=load(n,pieces=[i])
    w,v=axisfit(m)
    if ax is None:
        print(n,i,'eig',w.round(3),v.T.round(3).tolist())
        # choose the eigenvector that differs from other two
        j=np.argmax(abs(w-np.median(w)));ax=v[:,j];ax=ax*np.sign(ax[2] if abs(ax[2])>.2 else ax[0])
    prof(m,ax,f'{n} {i}')
B='CenterConsoleBezels_a.';C='CenterConsoleStructure_a.'
for i in(1,2,4):do(B+'chrome',i)
for i in(0,1,2,3,5):do(B+'metalpainted_001',i)
do(C+'blkplastic_lgl',0);do(C+'blkplastic_rough',0)
do(C+'chrome',1);do(C+'exhausthole',1);do(C+'metalpainted_001',1);do(C+'chrome',2);do('CenterConsoleStructure_label_a.screw_002',0)
for i in(1,2,3,5):do('shifterAssy_a.chrome',i)
do('handBrake_a.metalpainted_001',0);do('handBrake_a.metalpainted_001',2)
