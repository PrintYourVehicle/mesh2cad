from fr import *
g=load('steeringColumn_a.blkplastic_lgl',pieces=[1]);rod=load('steeringColumn_a.metalpainted_001',pieces=[0])
G=g.vertices;c0=G.mean(0);_,_,Vt=np.linalg.svd(G-c0,full_matrices=False);d=Vt[0]*np.sign(Vt[0][0]);h=Vt[2]*np.sign(Vt[2][1]);w=np.cross(h,d)
V=rod.vertices;k=V[:,0]<480;p0,p1=V[k].mean(0),V[~k].mean(0);t0=(p0-c0)@d
print('axis offset of the rod',((p1-c0)-((p1-c0)@d)*d).round(3),((p0-c0)-((p0-c0)@d)*d).round(3),'t0',t0)
def rr(hw,hh,r):                                 # rounded rectangle, 16 control points, idx 0 = corner
    o=[]
    for sx,sy,first in((1,1,1),(-1,1,0),(-1,-1,1),(1,-1,0)):
        a=r*.17
        co=(sx*(hw-a),sy*(hh-a));tx=(sx*(hw-r*.95),sy*hh);ty=(sx*hw,sy*(hh-r*.95))
        o+=[co]+([tx,(0,sy*hh),(-sx*(hw-r*.95),sy*hh)] if first else [ty,(sx*hw,0),(sx*hw,-sy*(hh-r*.95))])
    return np.array(o)
def ci(r):
    a=np.radians(45)+2*np.pi*np.arange(16)/16;return circle_scale(16)*r*np.c_[np.cos(a),np.sin(a)]
c=Cage('column stalk');rows=[]
def put(t,q):rows.append(c0+d*t+q[:,:1]*w+q[:,1:]*h-d*(1.3*(t>7)*np.clip(1-(q[:,:1]/9.)**2,0,1)))   # end face is hollowed 1 mm along its length, as in the mesh
R=3.24
put(t0,ci(R-1.2));put(t0,ci(R-.3));put(t0+.6,ci(R));put(t0+3,ci(R))
for t in(-160,-125,-90,-62,-53,-51.9):put(t,ci(R))
S=lambda t:(5.57+(t+51.3)*.0502,3.70+(t+51.3)*.0268);M=lambda t:(7.55+(t+34)*.0389,5.26+(t+34)*.0236)
a,b=S(-51.3);put(-51.3,rr((R+a)/2*.93,(R+b)/2,1.6));put(-51.3,rr(a-.5,b-.45,1.9));put(-51.1,rr(a,b,2.2));put(-50.4,rr(*S(-50.4),2.2));put(-43,rr(*S(-43),2.2));put(-35,rr(*S(-35),2.2));put(-34.1,rr(*S(-34.1),2.2))
a,b=M(-34);put(-34.0,rr(6.95,4.75,2.4));put(-33.95,rr(a,b,2.6));put(-33.2,rr(*M(-33.2),2.6))
for t in(-22,-11,-3.):put(t,rr(*M(t),2.6))
for t,x_,y_ in((-1.45,8.82,6.03),(-1.2,8.8,6.01),(-1.1,8.3,5.5),(-.75,8.3,5.5),(-.65,8.84,6.05),(-.4,8.87,6.09),(1.4,9.2,6.5),(3.4,9.95,7.12),(5.3,10.75,7.62),(6.5,10.95,7.68),(7.6,10.2,6.75),(8.45,9.0,5.4),(8.6,7.6,4.2),(8.6,5.8,3.0)):put(t,rr(x_,y_,2.8))
I=c.grid(rows,wrap_v=True);c.cap(I[0]);G=c.cap(I[-1])
for i in G[1:-1,1:-1].ravel():
    p=np.array(c.P[i])-c0;c.P[i]=(c0+(p@w)*w+(p@h)*h+d*(8.6-1.3*max(0,1-(p@w/9.)**2))).tolist()
c.orient('out')
T=trimesh.util.concatenate([g,rod])
save(c,'steering',target=T,material='plastic',views=((-.2,.9,.5),(.3,-.9,.5),(0,0,1)),notes='Rod and grip in one closed solid. Tiny ribs on the end of the grip and its printed symbols are left out.')
sheet(c,T,'stalk_c.png',views=((-.2,.9,.5),(.8,.8,.5),(0,0,1)),crop=(c0-d*18,85))
# bolts
b=Cage('column bolts')
for x0,x1,sg in((345.3,333.3,-1),(409.2,421.2,1)):
    y0,z0,r=-368.9,466.08,11.08;H_=[np.array([np.cos(q),np.sin(q)])*r for q in np.radians(np.arange(0,360,60))]
    ring=np.array([q for i in range(6) for q in(H_[i],(H_[i]+H_[(i+1)%6])/2)]);rad=np.linalg.norm(ring,axis=1)[:,None]
    P=lambda xx_,q:np.c_[np.full(12,float(xx_)),y0+q[:,0],z0+q[:,1]]
    o=Cage('b');I=o.grid([P(x0,ring*.6),P(x0,ring),P(x1-sg*1.,ring),P(x1,ring*.90),P(x1,ring*.62)],wrap_v=True)
    for q in(1,2,3):o.crease(I[q],10,closed=True)
    for j in range(0,12,2):o.crease(I[1:4,j],10)
    o.cap(I[0]);o.cap(I[-1]);o.orient('out');b.add(o)
tb=load('steeringColumn_a.metalpainted_001',pieces=[1,2])
save(b,'steering',target=tb,material='metal',views=((-.7,-.5,.5),(.7,.5,.5),(1,0,0)),notes='Two hexagon heads, 1 mm chamfer added.')
