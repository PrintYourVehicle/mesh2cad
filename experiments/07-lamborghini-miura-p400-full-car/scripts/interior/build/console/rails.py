from itk import *
import sys
from arch import flips
G='console';L='CenterConsoleStructure_a.blkleather_mgl'
def bar(name,xc,ST,hw=7.4,foot=(),endn=False,startn=False,vert=False,ins=1.5):
    """padded rail, closed. ST: [(T(y,z) top line, B(y,z) bottom line)] stations front -> rear; xc: centre x or list. foot: stations whose bottom edge is a real corner."""
    c=Cage(name);T=np.array([s[0] for s in ST],float);B=np.array([s[1] for s in ST],float);n=len(ST);X=[]
    for i in range(n):
        x=xc if np.isscalar(xc) else xc[i];t=unit(T[min(i+1,n-1)]-T[max(i-1,0)]);nn=np.array([t[1],-t[0]])
        if (i==n-1 and endn) or(i==0 and startn):nn=unit(B[i]-T[i])
        if vert:nn=np.array([0.,-1.])
        q=ST[i][2] if len(ST[i])>2 else 7.5;s=T[i]+nn*q;m=(s+B[i])/2;o=T[i]-nn*.7
        X.append([(x-hw,*B[i]),(x-hw,*m),(x-hw,*s),(x-hw+ins,*o),(x+hw-ins,*o),(x+hw,*s),(x+hw,*m),(x+hw,*B[i])])
    I=c.grid(X,wrap_v=True)
    for r in(0,n-1):
        for k in range(3):c.F.append([int(I[r,k]),int(I[r,7-k]),int(I[r,6-k]),int(I[r,k+1])])
        c.crease(I[r],10,closed=True)
    c.crease(I[:,0]);c.crease(I[:,7])
    for f in foot:c.crease([I[f,0],I[f,7]])
    c.orient('out');return c
def strap(name,xc,T,B0,B1,hw=9.0,ends=True):
    """thin U clip over a rail: rows along the rail, columns inner side -> over the top -> outer side"""
    c=Cage(name);T=np.array(T,float);n=len(T);X=[]
    for i in range(n):
        t=unit(T[min(i+1,n-1)]-T[max(i-1,0)]);nn=np.array([t[1],-t[0]]);s=T[i]+nn*8;o=T[i]-nn*.7;bl=np.array(B0[i],float);br=np.array(B1[i],float)
        X.append([(xc-hw,*bl),(xc-hw,*((s+bl)/2)),(xc-hw,*s),(xc-hw+1.6,*o),(xc+hw-1.6,*o),(xc+hw,*s),(xc+hw,*((s+br)/2)),(xc+hw,*br)])
    I=c.grid(X);c.corner([I[0,0],I[0,-1],I[-1,0],I[-1,-1]]);c.orient(lambda p:(np.sign(p[0]-xc)*(abs(p[0]-xc)>5),0,0));
    return c
def parts():
    P=load(L,pieces=[1]);ce=P.triangles_center;z0=261.45
    def cut(k):m=P.copy();m.update_faces(k);m.remove_unreferenced_vertices();return m
    # left rail with the hump
    st=[((-281,284.9),(-281,264.)),((-262,283.2),(-262,262.6)),((-230,281.9),(-230,z0)),((-150,283),(-150,z0)),((-80,284),(-80,z0)),((-42,284.4),(-42,z0)),((-23,286.6),(-25,z0)),((-9,298.3),(-12,z0)),((4,307.3),(2,z0)),((26,308.4),(20,z0)),((48,308.2),(36,z0)),((62,302.),(48,z0)),((74,285.5),(57,z0)),((84,271.3),(64,z0)),((90.8,z0),(70,z0))]
    yield bar('console rail left front',123.7,st,endn=True,startn=True),cut((ce[:,0]>0)&(ce[:,2]<309)&(ce[:,1]>-281)),dict(views=('front34',(-.6,.7,.5),'left'),notes='Padded rail with thumb hump; closed solid, stands on the tunnel floor. Front end sits under the clip band.'),None
    # right grab rail with two windows
    s=[((-330,310.8),(-330,268.)),((-307,302.4),(-309,264.6)),((-284,296.),(-286,262.6)),((-265,297.5),(-262,261.7)),((-245,303.3),(-234,z0)),((-228,307.6),(-226,273)),((-211,308.5),(-218.5,286)),((-192,308.6),(-199,286)),((-155,308.5),(-158,286)),((-124,308.4),(-121,286)),((-111,308.3),(-104.5,286.2)),((-101,308.3),(-100.3,273)),((-96,308.3),(-96.3,z0)),((-90.5,308.3),(-90.1,z0)),((-85.5,308.2),(-86,273)),((-75,308.2),(-81,286.3)),((-62,308.2),(-66,286.3)),((-22,308.1),(-22,286)),((18,307.9),(20,286)),((35,307.7),(38,285.8)),((48,307.6),(55.,285.6)),((59,307.),(58.4,273)),((69,305.6),(61,z0)),((82,299.8),(77,z0)),((96,290.),(94,z0)),((112,279.2),(112,z0))]
    yield bar('console grab rail right',-121.4,s,foot=(4,12,13,22),startn=True,endn=True),cut((ce[:,0]<-111.5)&(ce[:,2]<312)&(ce[:,1]>-330)),dict(views=((-.7,-.5,.5),(.7,.6,.5),'right'),notes='One closed solid with both finger windows open; each window edge is one continuous crease. Ends sit under the two clip bands.'),None
    s=[((112,280.6),(112,z0)),((170,280.4),(170,z0)),((235,280.6),(235,z0)),((300,280.9),(300,z0)),((345,281.6),(343,z0)),((368,282.8),(366,z0)),((385,289.),(385,262.4)),((400,301.3),(401.,263.2)),((418,316.6),(411,277.8)),((436,331.9),(423,295.6),4.),((463,354.9),(436,314.9))]
    yield bar('console rail right rear',-120.1,s,foot=(7,),endn=True),load(L,pieces=[2]),dict(views=((-.7,-.5,.5),(.7,-.6,.5),'right'),notes='Closed solid; runs out flush on the backrest. The game mesh dives behind the backrest skin, that hidden bit is dropped.'),None
    z=lambda y:np.interp(y,[-657,-612,-560,-495,-431,-380,-340,-309,-280,-250,-220],[328,317,305,290,277,271.5,267.5,264.6,263,262,261.5])
    T=[(-342,322.8),(-329,313.2),(-316,306.6),(-303.5,302.6)];b=[-352,-338,-323.5,-309.5]
    yield strap('console clip band right front',-123.0,T,[(y,z(y)+3.6) for y in b],[(y,z(y)+1.) for y in b]),load(L,pieces=[3]),dict(views=((-.7,-.6,.5),(.7,.6,.5),'right')),1.5
    T=[(-292.5,292.2),(-284,289),(-276,286.8),(-267.5,285.8)];b=[t[0] for t in T]
    yield strap('console clip band left front',123.7,T,[(y,z(y)+.6) for y in b],[(y,z(y)+3.) for y in b]),load(L,pieces=[5]),dict(views=((.7,-.6,.5),(-.7,.6,.5),'left')),1.5
    T=[(101,290.5),(109,286.4),(117,283.4),(125,282.3)];b=[99.5,107.8,116,124]
    yield strap('console clip band right rear',-120.0,T,[(y,264.) for y in b],[(y,262.2) for y in b],hw=9.1),load(L,pieces=[4]),dict(views=((-.7,-.6,.5),(.7,.6,.5),'right')),1.5
    c=Cage('console tray strap');X=[[(-110.4,y,264.7),(-104,y,264.7),(-98,y,264.7),(-92.9,y,264.6),(-92.6,y,258),(-92.5,y,240),(-92.5,y,221)] for y in(61.5,82,103,123.5)];I=c.grid(X);c.corner([I[0,0],I[0,-1],I[-1,0],I[-1,-1]]);c.orient(lambda p:(1,0,1))
    yield c,cut((ce[:,0]>-111)&(ce[:,0]<0)&(ce[:,1]>50)&(ce[:,2]<268)),dict(views=((.6,-.6,.6),(.7,.6,.5),'front'),notes='Leather tab over the edge of the tray, separate from the rail so both stay clean.'),3.
if __name__=='__main__':
    for c,m,k,sol in parts():
        if sys.argv[1]!='all' and sys.argv[1] not in c.name:continue
        if len(sys.argv)>2:
            print(c.name,quality(c));print(deviation(c,m,6000));X,T,*_=limit(c);print('selfx',selfx(X,T));flips(c)
            if sol:X,T,*_=limit(thicken(c,sol));print('solid',selfx(X,T))
            sheet(c,m,'out/'+c.name.replace(' ','_')+'.png',views=k['views'],size=(560,400))
        else:save(c,G,target=m,solid=sol,material='leather',**k)
