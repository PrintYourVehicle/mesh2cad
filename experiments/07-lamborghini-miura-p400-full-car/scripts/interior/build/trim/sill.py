from rr import *
G='trim'
A0=A_(693.5,-508.8,180.6);A1=A_(718.5,-508.8,180.6);B0=A_(655.7,383.9,187.6);B1=A_(680.7,383.9,187.6)
S=[(0,-6.8),(0,-3.5),(0,0),(4.45,0),(4.45,-3.5),(20.6,-3.5),(20.6,0),(25,0),(25,-3.5),(25,-6.8),(20.6,-6.8),(4.45,-6.8)]
c=Cage('sill strip left');d=unit(B0-A0);L=np.linalg.norm(B0-A0);X=[]
for t in(0,5,L/2,L-5,L):
    r=[]
    for u,v in S:
        k=t/L;p=(A0+(B0-A0)*k)+A_(u,0,v)
        p=p+d*(v*.52)*max(0,(t-L/2)/(L/2));r.append(p)   # rear end cut parallel to the b pillar
    X.append(r)
I=c.grid(X,wrap_v=True)
for k in(0,2,3,4,5,6,7,9):c.crease(I[:,k],3)
for e in(0,-1):
    i=I[e];c.crease(i,10,closed=True)
    for q in((0,1,4,11),(1,2,3,4),(11,4,5,10),(10,5,8,9),(5,6,7,8)):c.F.append([int(i[k]) for k in q])
    c.corner(i[[0,2,3,4,5,6,7,9]])
c.orient('out')
t=load('overheadConsole_a.chrome',pieces=[0])
save(c,G,mirror_copy=True,target=t,material='chrome',views=((-1,-1,.8),(-.6,1,.6),'top'),notes='Chrome sill scuff strip: U channel, closed solid.')
s=Cage('sill screws left')
for x,y,z in((696.05,-272.8,179.6),(704.95,-482.2,178.),(669.35,355.4,184.6),(678.25,146,182.9),(687.15,-63.4,181.3)):
    zc=lerp([A_(0,0,A0[2]-3.5)],[A_(0,0,B0[2]-3.5)],(y+508.8)/892.7)[0][2]
    cyl(s,(x,y,zc),(x,y,zc+9),[(2.2,.05),(3.85,.05),(3.85,.7),(3.1,1.45),(1.6,1.75)],n=8,sharp={1:10})
s.orient('out')
save(s,G,mirror_copy=True,target=load('pillarTrim_label_a.screw_002',box=((0,-900,0),(900,900,900))),material='metal',views=((-1,-1,.8),'top'),notes='Round domed screw heads (the game has flat 7.7 mm picture squares).')
sheet([c,s],load('overheadConsole_a.chrome','pillarTrim_label_a.screw_002'),'f1.png',views=((-1,-1,.8),(-.6,1,.6)),crop=((705,-490,178),60));sheet([c,s],load('overheadConsole_a.chrome','pillarTrim_label_a.screw_002'),'f2.png',views=((-1,-1,.8),(-.6,1,.6)),crop=((670,365,184),60))
