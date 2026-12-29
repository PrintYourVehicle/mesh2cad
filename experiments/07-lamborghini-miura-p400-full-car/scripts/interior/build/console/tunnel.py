from itk import *
G='console';L='CenterConsoleStructure_a.blkleather_mgl'
full=load(L,pieces=[0])
yz=np.array([(-615,329.9),(-578.2,320),(-542.8,311.8),(-495.4,300.7),(-430.9,286.1),(-380.1,277.1),(-340.3,271.3),(-308.5,266.9),(-281,263.8),(-250,262.3),(-222,261.4),(375,261.4),(401,263.0)])
fz=lambda y:float(np.interp(y,yz[:,0],yz[:,1]))
LIP=[(130.5,0),(136.8,4.0),(140.4,-4.6),(136.7,-8.7),(137.1,-11.4)]
LIPE=[(130.,.3),(135.4,.6),(139.2,-4.5),(135.,-8.3),(136.,-11.4)]
def lip(y,s):
    d=-1.3*max(0,(y+250)/650);nz=np.gradient(yz[:,1],yz[:,0]);k=float(np.interp(y,yz[:,0],nz)) if y<-222 else 0;n=unit((0,-k,1));t=[]
    w=float(np.clip((y-230)/171,0,1))
    for i,(x,h) in enumerate(LIP):
        e=LIPE[i];x=(1-w)*x+w*(e[0]+1.3);h=(1-w)*h+w*e[1]
        yy=y-h*.53 if y>400 else y
        p=np.array([s*(x+d*(i>0)),yy,fz(y)])+(n*h if y<=400 else np.array([0,0,h]));
        if y<=-614:p[1]=y;p[2]=fz(y)+h
        t.append(p)
    return t
def build():
    c=Cage('console tunnel')
    XS=[-78,-44.6,0,44.6,78];YS=[-238,-204.4,-161.5,-118.5,-85]
    cx,cy,hx,hy=-3.1,187.5,94,172.9;d=34
    XT=[cx-hx-18,cx-hx+d,cx,cx+hx-d,cx+hx+18];YT=[cy-hy-18,cy-hy+d,cy-58,cy+58,cy+hy-d,cy+hy+18]
    rows=[(-281,XS)]+[(y,XS) for y in YS]+[(-44,[(a+b)/2 for a,b in zip(XS,XT)])]+[(y,XT) for y in YT]+[(401,XT)]
    X=[]
    for y,xs in rows:
        l=lip(y,-1)[::-1];r=lip(y,1)
        xx=[*xs]
        if y in YS and 0:pass
        xx=[-121,*xx,121];X.append(l+[(x,y,fz(y)) for x in xx]+r)
    I=c.pts(np.array(X));I=np.array(I).reshape(len(rows),-1)
    a=6;skip={(i,a+j) for i in range(1,5) for j in range(4)}|{(i,a+j) for i in range(7,12) for j in range(4)}
    c.faces(I,skip=skip)
    ring=lambda i0,i1,j0,j1:[I[i0,j] for j in range(j0,j1)]+[I[i,j1] for i in range(i0,i1)]+[I[i1,j] for j in range(j1,j0,-1)]+[I[i,j0] for i in range(i1,i0,-1)]
    # shifter opening
    R=ring(1,5,a,a+4);xs=[-62.6,-44.6,0,44.6,62.6];ys=[-222.4,-204.4,-161.5,-118.5,-100.5]
    q=[(x,ys[0]) for x in xs[:-1]]+[(xs[-1],y) for y in ys[:-1]]+[(x,ys[-1]) for x in xs[:0:-1]]+[(xs[0],y) for y in ys[:0:-1]]
    r1=c.pts([(x,y,fz(y)) for x,y in q]);c.faces([R,r1],wrap_v=True)
    # tray
    R=ring(7,12,a,a+4);prev=R
    def rr(off,z):
        x0,x1,y0,y1=cx-hx-off,cx+hx+off,cy-hy-off,cy+hy+off;xs=[x0,XT[1],XT[2],XT[3],x1];ys=[y0,*YT[1:5],y1]
        if off<-10: # straight inner grid, corner softly pulled
            pass
        q=[(x,ys[0]) for x in xs[:-1]]+[(xs[-1],y) for y in ys[:-1]]+[(x,ys[-1]) for x in xs[:0:-1]]+[(xs[0],y) for y in ys[:0:-1]]
        return c.pts([(x,y,z) for x,y in q])
    for off,z in((8,261.4),(0,261.4),(0,251),(0,229),(-.2,219.75),(-9,219.75)):
        r=rr(off,z);c.faces([prev,r],wrap_v=True);prev=r
    # tray floor grid 5 x 4 inside the last ring
    D=np.zeros((6,5),int);p=prev;D[0,:4]=p[0:4];D[:5,4]=p[4:9];D[5,4:0:-1]=p[9:13];D[5:0:-1,0]=p[13:18]
    for i in range(1,5):
        for j in range(1,4):D[i,j]=c.pts([(XT[j],YT[i],219.75)])[0]
    c.faces(D)
    # front lip arms
    ya=[-281,-291,-314,-345,-388,-438,-495,-555,-615]
    for s,cols in((-1,range(5)),(1,range(12,17))):
        prev=I[0,list(cols)]
        for y in ya[1:]:
            l=lip(y,s);l=l[::-1] if s<0 else l;r=c.pts(l);c.faces([prev,r]);prev=r
        c.corner([prev[0],prev[-1]])
    c.corner([I[-1,0],I[-1,-1]])
    # bottom hem gets a little more substance: nothing
    c.weld(1e-6);c.orient(lambda p:(0,0,1));return c
if __name__=='__main__':
    c=build();print(quality(c));m=full.copy();ce=m.triangles_center
    k=(ce[:,1]<401)&~((ce[:,1]>400.5)&(ce[:,2]>264));m.update_faces(k);m.remove_unreferenced_vertices()
    import sys
    if len(sys.argv)>1:
        print(deviation(c,m));X,T,*_=limit(c);print('selfx',selfx(X,T));from arch import flips;flips(c);s=thicken(c,3.);X,T,*_=limit(s);print('solid',selfx(X,T))
        import bpy;from mathutils.bvhtree import BVHTree
        t=BVHTree.FromPolygons(X.tolist(),T.tolist());print([(X[T[a]].mean(0).round(1).tolist(),X[T[b]].mean(0).round(1).tolist()) for a,b in t.overlap(t) if a<b and not set(T[a])&set(T[b])][:20])
        sheet(c,m,'out/tunnel.png');sheet(c,m,'out/tunnel_c.png',views=('front34',(-.6,-.5,.6),(.6,.7,.5)),crop=((60,-250,262),210))
        sheet(c,m,'out/tunnel_d.png',views=('front34',(-.6,-.5,.6),'top'),crop=((95,370,262),130))
    else:save(c,G,target=m,solid=3.,material='leather',notes='Part line to the backrest is the fold at y=401. Tray and floor in one sheet; both openings are clean rounded rectangles. Front ends of the lip run along the arch legs as in the game mesh.')
