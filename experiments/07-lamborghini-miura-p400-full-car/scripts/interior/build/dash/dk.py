from itk import *
def sec(m,o,n):
    """plane section as segments (S,2,3)"""
    n=unit(n);V=np.asarray(m.vertices);d=(V-np.asarray(o,float))@n+1e-7;F=m.faces;out=[]
    D=d[F]
    for f,q in zip(F,D):
        p=[]
        for i in range(3):
            a,b=q[i],q[(i+1)%3]
            if (a>0)!=(b>0):p.append(V[f[i]]+(V[f[(i+1)%3]]-V[f[i]])*a/(a-b))
        if len(p)==2:out.append(p)
    return np.array(out).reshape(-1,2,3)
def ploc(pl,name,ms,planes,ax2,lim=None,cols=2,w=11,h=6):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    r=-(-len(planes)//cols);f,ax=plt.subplots(r,cols,figsize=(w*cols,h*r),squeeze=False)
    for a,(o,n) in zip(ax.ravel(),planes):
        for m,c in ms:
            s=sec(m,o,n)
            for q in s:a.plot(q[:,ax2[0]],q[:,ax2[1]],c,ms=4,lw=1)
        a.set_aspect('equal');a.grid(alpha=.3);a.set_title(str((o,n)),fontsize=9)
    f.tight_layout();f.savefig(name,dpi=60);plt.close(f)
