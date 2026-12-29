"""All trim curves of the outer skin: fair curves through the game mesh's panel edges, laid on the master skin."""
import numpy as np,trimesh,skinlib as S
from loops import loops
from chains import chains
from scipy.spatial import cKDTree
M={}
for n in ['front_clam_sym','door_left','cabin','rear_clam']:
    m=trimesh.load(f'targets/{n}.obj',process=False,force='mesh');m.merge_vertices();M[n]=(m,[np.array(m.vertices[l]) for l in loops(m)])
def seg(n,i,A,B,via):
    P=M[n][1][i];P=P[:-1] if np.allclose(P[0],P[-1]) else P;D=S.dens(np.vstack([P,P[:1]]),1.)[:-1];t=cKDTree(D);a,b,v=[t.query(q)[1] for q in(A,B,via)];n_=len(D)
    f=(v-a)%n_<(b-a)%n_;ix=(a+np.arange((b-a)%n_+1))%n_ if f else (a-np.arange((a-b)%n_+1))%n_;return D[ix]
def on(P): return S.project(P)[0]
def curve(name,P,span=150,keep=False):
    q=S.fair(P,span);
    if not keep: q=S.fair(on(q),span*.7);q=on(q)
    S.save(name,q);d=cKDTree(q).query(P)[0];print(f'{name:14s} len {np.linalg.norm(np.diff(q,axis=0),axis=1).sum():6.0f}  off the mesh edge p50 {np.median(d):.2f} max {d.max():.2f}');return q
def offset(Q,w):
    q,n,_=S.project(Q);t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];return on(q+np.cross(n,t)*w)
def gap(name,a,b,width=4.,span=170):
    """uniform shut line: middle of the two mesh edges, then +- half the gap"""
    t=cKDTree(b);d,i=t.query(a);ok=d<25;mid=S.fair((a[ok]+b[i[ok]])/2,span);mid=on(mid);S.save(name+'_mid',mid)
    s=np.sign((np.cross(S.project(mid[len(mid)//2:len(mid)//2+1])[1],np.gradient(mid,axis=0)[len(mid)//2:len(mid)//2+1])@(a[ok][len(mid)//2 if len(mid)//2<ok.sum() else ok.sum()//2]-mid[len(mid)//2]))[0])
    A=S.fair(offset(mid,s*width/2),span*.7);B=S.fair(offset(mid,-s*width/2),span*.7);A,B=on(A),on(B);S.save(name+'_a',A);S.save(name+'_b',B)
    print(f'{name}: mesh gap p50 {np.median(d[ok]):.1f} (min {d[ok].min():.1f} max {d[ok].max():.1f}) -> uniform {width}');return mid
F='front_clam_sym'
f_side=seg(F,0,(704,-452,617),(843,-556,173),(874,-550,400)); d_side=seg('door_left',0,(709,-439,616),(843,-544,174),(874,-540,400))
gap('g_front',f_side,d_side)
d_rear=seg('door_left',0,(834,389,180),(795,641,621),(868,560,450)); c_front=seg('cabin',0,(834,405,181),(795,650,628),(868,570,450)); gap('g_door',d_rear,c_front)
c_up=seg('cabin',0,(795,650,628),(587,750,877),(740,705,752)); curve('cabin_front_up',c_up)
c_rear=seg('cabin',0,(832,855,188),(605,824,888),(868,815,450)); r_front=seg('rear_clam',0,(831,867,186),(607,835,886),(868,830,450)); gap('g_rear',c_rear,r_front)
curve('fc_rear1',seg(F,0,(0,-719,615),(357,-677,615),(200,-705,615)),200); curve('fc_rear2',seg(F,0,(357,-677,615),(374,-640,617),(366,-658,616)),60); curve('fc_rear3',seg(F,0,(374,-640,617),(704,-452,617),(550,-560,617)),200)
curve('fc_bottom',seg(F,0,(843,-556,173),(846,-837,168),(845,-700,170)),300)
arch=seg(F,0,(846,-837,168),(518,-1579,19),(888,-1250,522))
curve('leg_bottom',seg(F,0,(518,-1579,19),(519,-1933,111),(518,-1750,60)),180)
curve('tab1',seg(F,0,(519,-1933,111),(472,-1938,106),(495,-1936,108)),100);curve('tab2',seg(F,0,(472,-1938,106),(448,-1896,87),(471,-1921,98)),60)
curve('chin_bottom',seg(F,0,(448,-1896,87),(0,-1914,82),(200,-1908,82)),220)
curve('door_bottom',seg('door_left',0,(843,-544,174),(834,389,180),(840,0,175)),450)
curve('cabin_bottom',seg('cabin',0,(834,405,181),(832,855,188),(833,600,183)),300)
# mouth: upper lip and mouth end = mesh edge; lower side = the chin's fold line
mu=seg(F,1,(0,-2172,298),(706,-1979,263),(500,-2090,300));curve('mouth_up',mu,160)
fc=chains('targets/front_clam_sym.obj',7,True);cl=min((c[0] for c in fc if abs(c[1]-590)<4 and c[2]>40),key=lambda P:0);cl=cl if cl[0][0]<cl[-1][0] else cl[::-1]
ml=np.vstack([cl,seg(F,1,(585,-2005,204),(706,-1979,263),(653,-1990,217))[2:]]);curve('mouth_low',ml,150)
S.save('chin_band',seg(F,1,(0,-2050,192),(567,-1982,207),(300,-2035,195)))
sl=np.vstack([seg(F,4,(23,-2006,134),(24,-2037,161),(200,-2035,159))]);
# closed openings
hl=[c for c in fc if c[2]<30 and c[2]>15 and 1100<c[1]<1260 and np.linalg.norm(c[0][0]-c[0][-1])<5];hl.sort(key=lambda c:-c[1]);print('headlight loops',[(round(c[1]),round(c[2])) for c in hl])
def closed(name,P,h,skin):
    q=S.fair_closed(P,h);q=on(q) if skin else q;S.save(name,q,True);d=cKDTree(S.dens(np.vstack([q,q[:1]]),.5)).query(P)[0];print(f'{name}: {h} harmonics, off the mesh outline p50 {np.median(d):.2f} max {d.max():.2f}')
    return q
closed('hl_outer',hl[0][0],6,True);closed('hl_mid',hl[-1][0],6,False);closed('hl_inner_own',M[F][1][2] if M[F][1][2][:,0].mean()>0 else M[F][1][3],6,False)
vent=max((c for c in fc if 1250<c[1]<1350),key=lambda c:c[2])[0];S.save('vent_raw',vent,True);S.save('vent_inner_raw',M[F][1][6] if M[F][1][6][:,0].mean()>0 else M[F][1][5],True);S.save('slot_raw',M[F][1][4] if M[F][1][4][:,0].mean()>0 else M[F][1][3],True)
# arches: edge as the mesh has it, and the line where the lip leaves the skin
rc=chains('targets/rear_clam.obj',7,True);r3=max((c for c in rc if abs(c[1]-1036)<40),key=lambda c:c[2])[0];r3=r3 if r3[0][1]<r3[-1][1] else r3[::-1]
print('rear arch chain',r3[0],r3[-1])
c2=max((c for c in rc if abs(c[1]-1385)<50 and c[0][:,2].min()<60),key=lambda c:c[2])[0];c2=c2 if c2[0][2]>c2[-1][2] else c2[::-1]
ra=np.vstack([r3[r3[:,2]<=c2[0][2]][:int((r3[:len(r3)//2,2]<c2[0][2]).sum())],c2]);S.save('arch_rear_inner_raw',seg('rear_clam',0,(831,919,185),(559,1709,65),(880,1250,540)))
for nm,P in (('arch_front',arch),('arch_rear',ra)):
    e=S.fair(P,170);S.save(nm+'_edge',e);q,n,d=S.project(e);sd=np.einsum('ij,ij->i',e-q,n);k=np.linspace(0,len(e)-1,12).astype(int);print(nm,'edge height over the skin',[(e[i].round().astype(int).tolist(),round(sd[i],1)) for i in k],'fair off',cKDTree(e).query(P)[0].max().round(2))
curve('rear_bottom',seg('rear_clam',0,(559,1709,65),(564,1821,78),(561,1760,62)),200);curve('valance_front',seg('rear_clam',0,(517,1821,78),(0,1812,65),(250,1815,70)),40)
curve('rear_step',seg('rear_clam',0,(831,867,186),(831,919,185),(831,890,185)),100)
# the exhaust notch ends in a corner; a short straight edge joins it to the wheel-arch side
q=S.load('valance_front')[0];e=S.load('rear_bottom')[0][-1];n=int(np.linalg.norm(q[0]-e)/1.);S.save('valance_front',np.vstack([on(np.linspace(e,q[0],n,endpoint=False)),q]))
P=seg('rear_clam',0,(517,1821,78),(0,1812,65),(250,1815,70));print('valance',P[0],P[len(P)//2],P[-1],len(P))

for nm,w in (('arch_front',26),('arch_rear',24)):      # where the wheel-arch lip leaves the skin
    e=S.load(nm+'_edge')[0];q=on(e);b=offset(q,w);mid=len(q)//2;b=b if b[mid,2]>q[mid,2] else offset(q,-w);b=on(S.fair(b,150));S.save(nm+'_base',b);print(nm,'base',b[0].round(),b[mid].round(),b[-1].round())
# close what must close: both mouth curves end in the same mouth corner, and every curve that ends on the centre plane ends at x = 0
a=S.load('mouth_up')[0];b=S.load('mouth_low')[0];c=(a[-1]+b[-1])/2;w=np.linspace(0,1,len(a))[:,None]**8;a=a+w*(c-a[-1]);w=np.linspace(0,1,len(b))[:,None]**8;b=b+w*(c-b[-1])
S.save('mouth_up',a);S.save('mouth_low',b)
for n in ('mouth_up','mouth_low','fc_rear1','chin_bottom','valance_front','tail_edge','rear_crest'):
    P=S.load(n)[0]
    for e,t in ((0,1),(-1,-2)):
        if abs(P[e][0])<6: P[e][0]=0.;P[e+(1 if e==0 else -1)][0]=max(P[e+(1 if e==0 else -1)][0],.8);S.save(n,P);print(n,'centre end',P[e].round(2))
