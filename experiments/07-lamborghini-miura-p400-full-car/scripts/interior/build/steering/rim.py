from fr import *
w=load('steeringWheel_a.wood_001')
R=173.3;a=12.0;b=13.55;N=72;depth=3.05
amp=lambda q:{0:0.,330:.35,300:.93,270:1.,240:1.,210:.93,180:0.}.get(int(round(q)),0.)   # section angle 0=outer side, 270=back, 180=inner side
X=[]
for i in range(N):
    t=2*np.pi*i/N;row=[]
    for q in range(0,360,30):
        r=R+a*np.cos(np.radians(q));h=b*np.sin(np.radians(q))
        if i%2==0:                                        # valley: push in along the section, 36 valleys
            h+=depth*amp(q)          # pushed along the wheel axis, so the outline seen by the driver stays a true circle
        row.append([r*np.cos(t),r*np.sin(t),h])
    X.append(row)
c=Cage('steering wheel rim');c.grid(W(X),wrap_u=True,wrap_v=True);c.orient('out');c=interpolate(c)
save(c,'steering',target=w,material='wood',views=(ax,-ax+.35*x+.3*y,-ax*.3+x),notes='36 even finger grips, 3 mm deep (measured). Section 24 x 27 mm oval. Game rim is a 72 x 12 facet polygon; ours is a true circle through its corners.')
sheet(c,w,'rim_c.png',views=(-ax+.5*x,-ax-y*.8,ax),crop=(W([0,-173,0]),110))
