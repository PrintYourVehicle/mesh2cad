"""Special pictures: chassis, open door, exploded car, printed pieces, buck."""
import scene as S,colorsys
from scene import *
DOOR='door_outer door_inner_card glass_door_window seal_door_window door_handle door_latch door_hinge_upper door_hinge_lower'.split()
def chassis():return [n for n in J if J[n]['group'] in('chassis','suspension','wheels','steering') or n.startswith(('seat','steering_wheel')) or n.startswith('pedal')or n.startswith('gear')]
def expl(n,m):
    g=J[n]['group'];c=m.bounds.mean(0);s=np.zeros(3)
    if g in('chassis','suspension'):s[2]=0
    if g=='suspension':s+=[np.sign(c[0])*120 if 'front' in n else 0,260 if n.startswith('rear') else -160,-60]
    if g=='wheels':
        k=dict(tyre=0,rim_outer=150,hubcap=330,rim_inner=-110,bolts=230,valve=150,hub=70,brake_drum=-190,brake_shoes_plate=-260)[n.split('_',3)[3] if n.startswith('wheel_front') else n.split('_',2)[2]];sg=-1 if 'right' in n else 1;s+=[sg*(420+k),-160 if 'front' in n else 330,-20]
    if n=='body_lower_moulding':s[2]=480
    if g in('interior','controls','steering'):s[2]=820
    if g=='steering' and 'rack' in n or 'tie' in n or 'boot' in n:s[2]=140;s[1]=-420
    if n.startswith('steering_w') or n=='steering_column':s[2]=1000
    if n=='floor_mat':s[2]=700
    if n in('parcel_shelf',) or g=='controls' and n[:4] in('peda','swit','togg'):s[2]=900;s[1]=-430
    if n=='belt_strip':s[2]=1150
    if n=='body_upper_moulding' or g in('glass','trim','lights'):s[2]=1500
    if n.startswith('glass') or n.startswith('seal'):
        s[2]=1500;s[1]={'windscreen':-420,'rear_window':420}.get(n.split('_',1)[1],0);s[0]={'side_window_right':-420}.get(n.split('_',1)[1],0)
        if n.startswith('seal'):s[:2]*=.6
    if n.startswith('wiper'):s[1]=-520
    if g=='lights':s[1]=(-260 if c[1]<0 else 260)*(1.5 if 'lens' in n else 1)
    if n.startswith('bumper'):s=np.array([0,-420 if c[1]<0 else 420,1150.])
    if n=='rear_lifting_handle':s[1]=420;s[2]=1150
    if n in DOOR:s=np.array([650+(160 if n.startswith(('door_hinge','door_handle')) else -170 if n=='door_inner_card' else 330 if n.startswith('glass') else 230 if n.startswith('seal') else -80 if n=='door_latch' else 0),0,700.])
    if n=='filler_cap' or n.startswith('mirror'):s=np.array([-200,-60,1600.])
    if n=='badge_front':s[1]=-120
    return s
def pieces(k,parts=('body_upper_moulding','body_lower_moulding','door_outer','belt_strip')):
    i=0
    for n in parts:
        for r in json.load(open(f'{W}/slice/{n}.json'))['rows']:
            m=trimesh.load(OUT+'/print/'+r['file']);m.apply_transform(np.linalg.inv(np.array(r['T'])));m.merge_vertices(digits_vertex=4);c=m.bounds.mean(0);h=(i*.381966)%1;nm='pc%d'%(i%12)
            if nm not in bpy.data.materials:
                q=bpy.data.materials.new(nm);q.use_nodes=True;q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*[x**2.2 for x in colorsys.hsv_to_rgb((i%12)/12,.45,.92)],1);q.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45
            add(r['id'],m.vertices+(c-[0,30,560])*k+[0,0,120],m.faces,bpy.data.materials[nm],None,35);i+=1
def buck():
    D=pickle.load(open(W+'/buck3d.pkl','rb'));q=[]
    for n,c in(('ply1',(.72,.50,.28)),('ply2',(.55,.34,.17)),('ply3',(.40,.27,.15))):
        x=bpy.data.materials.new(n);x.use_nodes=True;x.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);x.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7;q.append(x)
    zu=min(v[:,2].min() for k,(v,f) in D.items() if k[0]=='U');zl=max(v[:,2].max() for k,(v,f) in D.items() if k[0]=='L')
    for k,(v,f) in D.items():
        v=v.copy()
        if k[0]=='U':v+=[-620,0,-zu]
        else:v=v*[1,-1,-1]+[620,0,zl]*np.array([1,1,1])
        o=add(k,v,f,q[0 if k[1]=='S' else 1 if k[1]=='X' else 2],None,10)
def run(a,sm):
    wipe();o=f'{W}/r/{a}.png';z=dict(x=int(1600*sm),y=int(1000*sm),spp=18 if sm==1 else 16);S.light()
    if a=='chassis':car(chassis());S.go((38,1.5,3.8,.40,64),o,**z)
    if a=='chassis_rear':car([n for n in chassis() if not n.startswith(('seat_b','steering_wheel'))]);S.go((150,1.6,3.6,.32,66),o,**z)
    if a=='open_door':car([n for n in J if n not in DOOR]);S.go((72,1.1,4.35,.58,66),o,**z)
    if a=='exploded':
        car(None,expl);bpy.data.objects['cove'].scale=(1.5,1.6,1.4);z.update(x=int(1500*sm),y=int(1700*sm));S.go((40,2.3,6.5,1.22,60),o,**z)
    if a=='print_pieces':pieces(.38);z.update(y=int(1200*sm));S.go((38,1.7,5.0,.70,62),o,**z)
    if a=='buck':buck();S.go((25,1.9,4.8,.33,64),o,**z)
    if a=='wheel':car();S.go((62,.55,1.75,.25,70),o,**z) if 0 else None;cam((1.35,-1.35,.42),(.42,-.42,.2),70);render(o,**z)
    if a=='cutaway':car([n for n in J if n not in('body_upper_moulding','belt_strip','seal_windscreen','seal_side_window_right','seal_rear_window','glass_windscreen','glass_side_window_right','glass_rear_window') and n not in DOOR and J[n]['group'] not in('trim',) and not n.startswith(('headlight','tail','side_lamp'))]);S.go((40,1.6,4.15,.42,64),o,**z)
if __name__=='__main__':
    sm=float(sys.argv[2]) if len(sys.argv)>2 else 1
    os.makedirs(W+'/r',exist_ok=True)
    for a in sys.argv[1].split(','):run(a,sm);print('did',a,flush=True)
