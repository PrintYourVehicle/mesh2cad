"""Cut the skin into the two body mouldings, the door, glass, seals and the wheel wells. Everything is a solid. mm."""
from cad import *
T=4
G='body'
# ---------------- openings, from the model's own open edges ----------------
def L(name,lo,hi,pl,n=48,sm=.4):return fair(to2(loop(name,lo,hi),pl),n,sm)
ws=loop(BODY[0],[-305,-364,731],[305,-127,1134]);sd=loop(BODY[0],[-351,-253,715],[-291,456,1148]);rw=loop(BODY[0],[-164,596,863],[164,622,1076])
dr=loop(BODY[0],[301,-366,270],[492,452,1134]);dw=loop(BODY[2],[294,-251,715],[353,401,1103])
nrm=np.linalg.svd(ws-ws.mean(0))[2][2];nrm*=-np.sign(nrm[1]);FR=Plane(Vector(*map(float,ws.mean(0))),x_dir=(1,0,0),z_dir=Vector(*map(float,nrm)))       # windscreen plane, normal forwards
p_ws=fair(to2(ws,FR),56,.4);p_ws=(p_ws+0);p_sd=fair(to2(sd,SIDE),56);p_rw=fair(to2(rw,REAR),40);p_dr=fair(to2(dr,SIDE),72,.5);p_dw=fair(to2(dw,SIDE),56)
GAP=3.0
p_door=grow(p_dr,-GAP)                                      # door outline: 3 mm shut line all round
def cut_ws(d,a=-160,b=160):return prism(grow(p_ws,d) if d else p_ws,FR,a,b)
def cut_sd(d,a=-700,b=-150):return prism(grow(p_sd,d) if d else p_sd,SIDE,a,b)
def cut_rw(d,a=450,b=900):return prism(grow(p_rw,d) if d else p_rw,REAR,a,b)
def cut_dr(d,a=150,b=700):return prism(grow(p_dr,d) if d else p_dr,SIDE,a,b)
def cut_dw(d,a=150,b=700):return prism(grow(p_dw,d) if d else p_dw,SIDE,a,b)
np.savez(W+'/outlines.npz',ws=p_ws,sd=p_sd,rw=p_rw,dr=p_dr,dw=p_dw,door=p_door,fr_o=ws.mean(0),fr_n=nrm)
# belt slabs
UP=BELT.location*Pos(0,0,1000)*Box(3000,3000,2000);DN=BELT.location*Pos(0,0,-1000)*Box(3000,3000,2000)
def slab(a,b):return BELT.location*Pos(0,0,(a+b)/2)*Box(3000,3000,b-a)
# wells: (outer, inner) solids. inner is cut away, the 4 mm between them is the liner
def well(sx):     # inner wall at x=280 leaves room for the suspension tower
    yz=[(-760,60),(-760,350),(-345,350),(-300,335),(-262,150),(-240,60)]
    def w(d,x0):
        q=SP(yz).buffer(d,join_style=2);q=np.array(q.exterior.coords)[:-1];s=poly(q,SIDE,x0,620);s=fillet(s.edges().filter_by(Axis.X).group_by(Axis.Z)[-1],24+d) if 0 else s
        return s
    a,b=w(T,280-T),w(0,280)
    if sx<0:a,b=a.mirror(Plane.YZ),b.mirror(Plane.YZ)
    return a,b
def rbox(x0,x1,y0,y1,z0,z1,r,which='z'):
    b=box(x0,x1,y0,y1,z0,z1);return fillet(b.edges(),r) if r else b
wells=[well(1),well(-1)]
wells.append((poly(np.array(SP([(-235,60),(-235,372),(38,372),(108,190),(108,60)]).buffer(T,join_style=2).exterior.coords)[:-1],SIDE,-620,-292+T),poly([(-235,60),(-235,372),(38,372),(108,190),(108,60)],SIDE,-620,-292)))   # engine bay
def tun(d):
    a=extrude(REAR.offset(424-d)*(Pos(36,0)*Rectangle(198+2*d,2*(350+d))),amount=330+d);a=fillet(a.edges().filter_by(Axis.Y).group_by(Axis.Z)[-1],14+d)
    n=extrude(REAR.offset(645-d)*(Pos(0,300)*Circle(98+d)),amount=100);return a+n
wells.append((tun(T),tun(0)))
PAN=[(-170,-360),(170,-360),(170,-285),(55,-115),(-55,-115),(-170,-285)]
pan_o=poly(np.array(SP(PAN).buffer(T,join_style=2).exterior.coords)[:-1],TOP,175,300);pan_i=poly(PAN,TOP,175+T,400)
bulge=lambda d:Pos(332,500,255)*scale(Sphere(1),(62-d,118-d,94-d))
def common():
    global O,I,shell,t0,ap,fl
    t0=time.time();O,I=skin(0),skin(4);shell=O-I;fl=(skin(4)-skin(23))
    ap=((skin(4)-skin(19))&(cut_dr(T)-cut_dr(0)))+((skin(15)-skin(19))&(cut_dr(T)-cut_dr(-13)))
def holes(w=''):
    P=json.load(open(W+'/poses.json'));a=[];v=np.array
    p,n=map(v,P['cap']);a.append(cyl(p-n*25,p+n*20,17.6));p,n=map(v,P['wiper']);a.append(cyl(p-n*30,p+n*20,5.3))
    for x in(-79,79):a.append(cyl((x,560,414),(x,760,414),4.5))
    x=P['latch'];g=1.5 if w=='card' else .8
    a+=[box(x-24-g,x-14+g,-352-g,-300,686-g,702+g),cyl((x-60,-268,694),(x+40,-268,694),7.4)]
    if w=='card':a.append(box(x-26-g,x-12+g,-300-g,-236+g,672-g,716+g))
    else:a+=[cyl((x-40,q,z),(x+200,q,z),2.8) for q in(320,390) for z in(637,405)]
    return a
def s_lower():
    # ---- lower moulding ----
    low=(shell&DN)-cut_dr(0);Ilow=I&DN
    for o,i in wells:low=low+((o-i)&Ilow)
    for o,i in wells:low=low-i
    low=low+((bulge(0)-bulge(4))-skin(4));low=low-(bulge(4)&box(200,460,360,640,140,275))
    low=low+((pan_o&box(-400,400,-500,0,170,285))-pan_i-I);low=low-pan_i
    holes=[]
    flange=(fl&slab(-T,0))
    for o,i in wells:flange=flange-i
    low=low+(flange-cut_dr(0))
    # door aperture: return flange and stop, both in the lower and the upper moulding
    apl=ap&DN
    for o,i in wells:apl=apl-i
    low=big(low+apl)
    import chassis as CH
    for x,y in CH.MOUNT+CH.SEAT:low=low-Pos(x,y,250)*Cylinder(4.5,60)
    low=low-cyl((0,-455-18,178-25),(0,-455+80,178+111.3),19)                    # steering shaft
    low=low-((skin(0)-skin(15))&cut_dr(0))
    for y in(-200,0):low=low-box(-310,-250,y-16.5,y+16.5,205,244)
    for sx in(1,-1):low=low-box(min(sx*250,sx*300),max(sx*250,sx*300),-512,-478,205,231)
    save('body_lower_moulding',low,G,'body paint',note='tub: floor, wheel wells, engine bay, foot pan');print(time.time()-t0)
def s_upper():
    # ---- upper moulding ----
    up=(shell&UP)+(fl&slab(0,T))
    up=up-cut_dr(0)-cut_ws(0)-cut_sd(0)-cut_rw(0)+(ap&UP)
    hl=(0,577)                                                     # headlight pod in the nose
    pod=extrude(REAR.offset(-613)*(Pos(0,hl[1])*Circle(78)),amount=40);bore=extrude(REAR.offset(-700)*(Pos(0,hl[1])*Circle(66)),amount=200)
    up=up+(pod-skin(4))+extrude(REAR.offset(-613)*(Pos(0,hl[1])*Circle(78)),amount=12)-extrude(REAR.offset(-700)*(Pos(0,hl[1])*Circle(78.4)),amount=87)-bore
    for x,z,r,y0,y1 in((365,452,14,-800,-500),(-365,452,14,-800,-500),(306.5,645,14,560,800),(-306.5,645,14,560,800)):up=up-extrude(REAR.offset(y0)*(Pos(-x,z)*Circle(r)),amount=y1-y0)
    for q in holes():up=up-q
    save('body_upper_moulding',big(up),G,'body paint',note='bonnet, roof, pillars, tail');print(time.time()-t0)
def s_belt():
    # ---- belt strip: covers the joint, as on the real car ----
    strip=(skin(-8)-O)&slab(-21,21)
    strip=strip-cut_dr(0)
    for k,(o,i) in enumerate(wells[:2]):strip=strip-i
    for q in holes():strip=strip-q
    strip=strip-bulge(0);save('belt_strip',strip,G,'body paint',note='cover strip over the joint of the two mouldings, riveted')
    #dbelt=((skin(-8)-O)&slab(-21,21))&prism(p_door,SIDE,150,700)
def s_door():
    dbelt=((skin(-8)-O)&slab(-21,21))&prism(p_door,SIDE,150,700)
    wr=(skin(4)-skin(6.5))&(cut_dw(14)-cut_dw(0))
    # ---- door ----
    D=prism(p_door,SIDE,150,700);door=(shell&D)-cut_dw(0)
    ring=(skin(4)-skin(15))&(D-prism(grow(p_door,-T),SIDE,150,700))          # folded edge, stops 0-4 mm before the stop face
    wr=(skin(4)-skin(6.5))&(cut_dw(14)-cut_dw(0))
    print([ (n,q.volume/1e3) for n,q in dict(D=D,door=door,ring=ring,wr=wr,dbelt=dbelt).items()]);door=door+ring+wr+dbelt
    for q in holes():door=door-q
    save('door_outer',big(door),G,'body paint',note='side hinged at the rear edge, as on the car')
    di=(skin(15)-skin(19))&prism(grow(p_door,-15.5),SIDE,150,700);di=di-cut_dw(16)
    for q in holes('card'):di=di-q
    di=di-wells[0][0];save('door_inner_card',bodies(di)[0],'interior','trim card',note='flat inner card, screwed to the door')
def s_glass(which=None):
    wr=(skin(4)-skin(6.5))&(cut_dw(14)-cut_dw(0))
    # ---- glass and seals ----
    for n,c,how in(('windscreen',cut_ws,''),('side_window_right',cut_sd,''),('rear_window',cut_rw,''),('door_window',cut_dw,'')):
        g=(skin(.5)-skin(3.5))&c(-3.5);save('glass_'+n,g,'glass','clear polycarbonate 3 mm','sheet',note='cut flat, bends on fitting')
        s=((skin(-2.5)-skin(6.5))&(c(9)-c(-9)))-g-((O-I)-c(0));
        if n=='door_window':s=s-wr
        save('seal_'+n,big(s),'glass','rubber','print',note='H-section glazing rubber: buy 4 mm / 3 mm H-section or print in TPU')
    print(time.time()-t0)

if __name__=='__main__':
    common()
    for a in sys.argv[1:]:globals()['s_'+a]()
