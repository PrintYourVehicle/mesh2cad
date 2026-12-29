from k import *
from scipy.interpolate import CubicSpline
G='trim'
s=load('pillarTrim_a.rubbertrim',pieces=[0]);t=load('pillarTrim_a.rubbertrim',pieces=[1])
I1=A_((0,-626.2,614.6),(74.6,-623.9,614.5),(187.5,-617.2,614.4),(300.6,-603.4,614.9),(402.8,-582.8,615.3),(484.5,-554.2,615),(554.7,-519.8,614.4),(609.2,-482,614.3),(655.5,-439.3,614.8),(688.7,-392.3,615.5),(711.3,-337.5,615.9),(721.3,-276.1,617.7),(722.3,-245.1,619.3))
O1=A_((0,-630.3,630.6),(60.7,-628.1,630.5),(180.6,-621.2,630.3),(300.6,-607.4,630.3),(403.6,-586.8,630.5),(485.7,-558.1,631.2),(556.2,-523.2,632),(610.2,-485.8,632.5),(656.5,-443.1,633.1),(692.2,-395.4,633.6),(717.9,-340.2,634.4),(731.5,-274.5,635.2),(734.6,-240,635.4))
I2=A_((722.3,-245.1,619.3),(708.2,-203.3,651.8),(692.8,-161.5,685.1),(678.5,-127.4,712.1),(663.3,-95.4,737.5),(642.4,-54,770.2),(619.7,-12.8,801.7),(600.6,20.4,826.7),(577.1,58.9,854.2),(552,100.5,882.7),(541.1,122,898.7))
O2=A_((734.6,-240,635.4),(722.5,-206.4,663.5),(708.7,-170.8,693.2),(695,-139.4,718.2),(679.8,-108,742.6),(659.1,-66.9,775.1),(636.4,-26.1,806.8),(617.3,6.6,831.5),(594,44,858.5),(569.2,83.6,886.2),(549.5,113.5,908))
I3=A_((541.1,122,898.7),(495.5,116.2,905.6),(410.1,102.1,915.2),(321.8,91.9,922.1),(247,88.2,925),(134.1,86.5,927.2),(0,86.2,928))
O3=A_((549.5,113.5,908),(487.4,101.2,917.8),(413.5,86.5,924.9),(327.7,76.1,931.5),(234.4,71.2,935.2),(131.6,69.0,936.9),(0,68.1,937.2))
def dense(P,sym):
    # smoothing cubic through the vertices, parameter = chord length
    from scipy.interpolate import UnivariateSpline
    q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];w=np.ones(len(P));w[[0,-1]]=20
    f=[UnivariateSpline(q,P[:,k],w=w,s=3.0) for k in range(3)];x=np.linspace(0,q[-1],400);return np.stack([g(x) for g in f],1)
seg=[(dense(a,0),dense(b,0)) for a,b in((I1,O1),(I2,O2),(I3,O3))]
def at(k,d=None,f=None):  # point pair on segment k at distance d from its start (negative: from its end) or fraction f
    a,b=seg[k];M=(a+b)/2;L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(M,axis=0),axis=1))]
    x=f*L[-1] if f is not None else (d if d>=0 else L[-1]+d);h=lambda P:np.array([np.interp(x,L,P[:,j]) for j in range(3)]);return h(a),h(b)
D=20.
st=[at(0,f=f) for f in(0,.13,.26,.39,.52,.64,.75,.85,.93)]+[at(0,-D),at(1,0.),at(1,D)]+[at(1,f=f) for f in(.17,.34,.5,.66,.83)]+[at(1,-D),at(2,0.),at(2,D)]+[at(2,f=f) for f in(.2,.4,.6,.8,1.)]
C=np.array([(a+b)/2 for a,b in st]);A=np.array([unit(b-a) for a,b in st]);m=lambda X:np.vstack([X,(X*[-1,1,1])[1:-1][::-1]])
C=m(C);A=m(A);n=len(C)
# section (u along the seal's width, v: minus = cabin side); limit surface goes through these points
S=A_((-8.4,.6),(-3.6,-4.4),(3.,-2.7),(4.2,-1.7),(6.4,-2.3),(8.5,.4),(7.4,3.),(-7.,3.));k=len(S)
M=np.zeros((k,k))
for i in range(k):M[i,i]=4/6;M[i,(i+1)%k]=M[i,i-1]=1/6
S=np.linalg.solve(M,S)
T=np.roll(C,-1,0)-np.roll(C,1,0);X=[]
for c0,a,tt in zip(C,A,T):
    tt=unit(tt);a=unit(a-tt*(a@tt));v=np.cross(tt,a);X.append([c0+a*p+v*q for p,q in S])
c=Cage('windscreen seal');c.grid(X,wrap_u=True,wrap_v=True);c.orient('out')
if __name__=='__main__':
    tg=trimesh.util.concatenate([s,t])
    save(c,G,target=tg,material='rubber',views=('front34','rear34','top',(0,1,-.3)),notes='One closed solid sweep with the same 17 mm section everywhere (the game mesh is an open strip with a different, 8 mm deep filler along the roof edge, hence up to ~5 mm there). Four corners rounded.')
    ap=Cage.of(json.load(open('/root/work/parts/trim/a_pillar_trim_left/a_pillar_trim_left.json')));hd=Cage.of(json.load(open('/root/work/parts/trim/headliner/headliner.json')))
    al=load('pillarTrim_a.rubbertrim','pillarTrim_a.blkleather_mgl','pillarTrim_a.fabric_001')
    sheet([c,ap,hd],al,'s1.png',views=((-1,-.3,.1),(-.6,1,.2)),crop=((715,-240,625),130));sheet([c,ap,hd],al,'s2.png',views=((-1,.7,-.9),(-.3,-.8,.9)),crop=((540,120,895),130))
