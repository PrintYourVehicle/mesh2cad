from src import *
c=Cage('seat runners left')
for q in sorted(F.split(only_watertight=False),key=lambda q:q.bounds[0,0]):
    v=q.vertices;x0,x1=v[:,0].min(),v[:,0].max();cx=(x0+x1)/2;f=v[abs(v[:,1]-v[:,1].min())<1];r=v[abs(v[:,1]-v[:,1].max())<1]
    zf,zr=f[:,2].min(),r[:,2].min();w=(x1-x0)/2;ya,yb=v[:,1].min(),v[:,1].max()
    # half section (x, z) outer / inner from the centre outwards: channel with rounded bends and turned-in lips (chamfers in the game mesh)
    O=[(w-12,0),(w-3,0),(w,3),(w,11),(w,17),(w-3.2,21)];I=[(w-12,3.7),(w-5,3.7),(w-3.8,5),(w-3.8,11),(w-3.8,16),(w-6,18.1)]
    sec=[(-a[0],a[1]) for a in O][::-1]+O;sin=[(-a[0],a[1]) for a in I][::-1]+I
    g=[[[(cx+x,y,zf+(zr-zf)*(y-ya)/(yb-ya)+z) for x,z in s] for y in np.linspace(ya,yb,4)] for s in(sec,sin)]
    A=np.array(c.pts(g[0])).reshape(4,12);Bi=np.array(c.pts(g[1])).reshape(4,12);c.faces(A);c.faces(Bi)
    for i in range(3):
        for j in(0,11):c.F.append([int(k) for k in(A[i,j],A[i+1,j],Bi[i+1,j],Bi[i,j])])
    for i in(0,3):
        for j in range(11):c.F.append([int(k) for k in(A[i,j],A[i,j+1],Bi[i,j+1],Bi[i,j])])
        c.crease([*A[i],*Bi[i][::-1]],closed=True)
    for M in(A,Bi):
        for j in(0,11):c.crease(M[:,j])
    c.corner([M[i,j] for M in(A,Bi) for i in(0,3) for j in(0,11)])
c.orient('out')
save(c,'seats',target=F,mirror_copy=True,material='metal',views=('front34','rear34','front'),notes='Two open-top channels with turned-in lips; the game chamfers are modelled as rounded bends.')
sheet(c,F,'run.png',views=((.5,-1,.6),'front'),crop=((279,-178,103),70))
