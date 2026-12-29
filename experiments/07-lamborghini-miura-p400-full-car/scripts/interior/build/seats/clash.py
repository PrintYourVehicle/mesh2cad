from src import *
import glob
D={};G='/root/work/parts/seats'
for k in('seat_shell_left','seat_insert_left','headrest_left','headrest_buttons_left','seat_runners_left','seat_belt_left','seat_belt_steel_left'):
    X,T,*_=limit(json.load(open(f'{G}/{k}/{k}.json')),4);D[k]=trimesh.Trimesh(X,T,process=False)
    q=json.load(open(f'{G}/{k}/qa.json'));print(k,q['quads'],q['deviation_mm']['mesh_to_surface'],q['surface']['self_intersections'],q['surface']['volume_cm3'],q['surface']['step'].get('valid'))
def inside(a,b):
    v=D[a].vertices[::3];s=igl.signed_distance(v,D[b].vertices,D[b].faces.astype(np.int64))[0];i=s<-.05;print(a,'in',b,'pts',int(i.sum()),'deepest %.2f'%-s.min(),v[s.argmin()].round(0))
for a,b in(('seat_belt_left','seat_shell_left'),('seat_belt_left','seat_insert_left'),('seat_belt_steel_left','seat_insert_left'),('seat_belt_steel_left','seat_shell_left'),('seat_runners_left','seat_shell_left'),('seat_insert_left','seat_shell_left'),('headrest_buttons_left','headrest_left')):inside(a,b)
g=trimesh.util.concatenate([seat,P]);bt=trimesh.util.concatenate([load('seatBeltL_a.seat_belt_001',box=B),load('seatBeltL_a.steel',box=B)])
col=dict(seat_shell_left=(.35,.35,.37),seat_insert_left=(.75,.55,.35),headrest_left=(.35,.35,.37),headrest_buttons_left=(.9,.9,.9),seat_runners_left=(.6,.7,.6),seat_belt_left=(.25,.35,.65),seat_belt_steel_left=(.9,.85,.7))
M=[(m.vertices,m.faces,col[k]) for k,m in D.items()];M0=[(m.vertices,m.faces,c) for m,c in((seat,(.35,.35,.37)),(P,(.75,.55,.35)),(head,(.35,.35,.37)),(S,(.9,.9,.9)),(F,(.6,.7,.6)),(bt,(.25,.35,.65)))]
vs=[(-.7,-.9,.6),(.8,-.6,.4),(.7,.9,.5)]
ras.tile([[ras.render(m,v,(800,800)) for v in vs]+[ras.render(m,(-.5,-.8,.7),(800,800),crop=((330,170,150),330))] for m in(M0,M)]).save('all.png')
