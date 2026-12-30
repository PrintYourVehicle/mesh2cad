"""Numbered pictures of where each printed piece goes -> PIECE_MAP.pdf, and MANIFEST.csv"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from rq import *;from common import *
import json,colorsys,vtk,csv
from PIL import Image,ImageDraw,ImageFont
R=json.load(open(W+'/manifest.json'));F=lambda s,b=True:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
def fix():
    import manifold3d as M
    for r in R:
        f=OUT+'/print/'+r['file'];m=trimesh.load(f);m.merge_vertices(digits_vertex=5)
        if not m.is_watertight:
            done=False
            for d in(5,4,3):
                q=trimesh.load(f);q.merge_vertices(digits_vertex=d);q.update_faces(q.nondegenerate_faces());q.update_faces(q.unique_faces());q.remove_unreferenced_vertices()
                if q.is_watertight and abs(q.volume/1e3-r['cm3'])<.3:q.export(f);z=trimesh.load(f);z.merge_vertices(digits_vertex=5);print('repaired',r['file'],d,z.is_watertight);break
            from clash import man
            for e in(.02,.05,.1):
                k=man(m).simplify(e).to_mesh();q=trimesh.Trimesh(np.round(np.asarray(k.vert_properties)[:,:3],4),np.asarray(k.tri_verts),process=False);q.merge_vertices(digits_vertex=4);q.update_faces(q.nondegenerate_faces());t_=W+'/tmp.stl';q.export(t_);z=trimesh.load(t_);z.merge_vertices(digits_vertex=5)
                if z.is_watertight and abs(z.volume/1e3-r['cm3'])<.5 and np.abs(z.extents-m.extents).max()<.05:q.export(f);print('repaired',r['file'],e);break
            else:print('still open',r['file'])
def page(parts,title,k,views,c0=None,lab=lambda r:r['id']):
    s=Scene((1240,1010));i=0;A=[];Q=[]
    for r in R:
        if r['part'] in parts:
            m=trimesh.load(OUT+'/print/'+r['file']);m.apply_transform(np.linalg.inv(np.array(r['T'])));m.merge_vertices(digits_vertex=4);A.append((r,m))
    lo=np.min([m.bounds[0] for _,m in A],0);hi=np.max([m.bounds[1] for _,m in A],0);c0=(lo+hi)/2 if c0 is None else np.array(c0)
    for r,m in A:
        c=m.bounds.mean(0);d=(c-c0)*k;s.add(m.vertices+d,m.faces,colorsys.hsv_to_rgb((i*.381966)%1,.38,.97),feat=30);i+=1
        # label at the surface point nearest the piece centre, pushed outwards
        u=m.triangles_center;q=u[np.argmin(np.linalg.norm(u-c,axis=1))]+d;Q.append((q,lab(r)))
    ims=[];SEEN=set()
    for v in views:
        a=s.shot(v,zoom=1.25,up=(0,1,0) if abs(v[2])>5*(abs(v[0])+abs(v[1])) else (0,0,1));im=Image.fromarray(a[...,:3].copy());d_=ImageDraw.Draw(im);cr=s.r.GetActiveCamera().GetClippingRange();dv=np.array(v,float)/np.linalg.norm(v);W_=[]
        for q,t in Q:
            s.r.SetWorldPoint(*q,1);s.r.WorldToDisplay();x,y,z=s.r.GetDisplayPoint();xi,yi=int(x),int(y)
            if not(0<xi<1240 and 0<yi<1010):continue
            zb=s.w.GetZbufferDataAtPoint(xi,yi)
            if (z-zb)*(cr[1]-cr[0])>22:continue
            W_.append((x,1010-y,t));SEEN.add(t)
        for x,y,t in W_:
            w=d_.textlength(t,font=F(19));d_.rounded_rectangle((x-w/2-4,y-12,x+w/2+4,y+12),4,fill=(255,255,255),outline=(60,70,80));d_.text((x-w/2,y-11),t,font=F(19),fill=(0,0,0))
        ims.append(np.asarray(im));pg=Image.new('RGB',(2480,100+1015*((len(views)+1)//2)),'white');D=ImageDraw.Draw(pg);D.text((50,24),title,font=F(38),fill=(20,30,40))
    for j,a in enumerate(ims):pg.paste(Image.fromarray(a[...,:3]),((j%2)*1240,90+(j//2)*1015))
    print(title[:30],'never labelled:',sorted({t for _,t in Q}-SEEN));return pg
if __name__=='__main__':
    fix();V4=[(1,-1.1,.5),(-1,-1.1,.5),(1,1.1,.5),(-1,1.1,.5)];P=[]
    P.append(page(['body_upper_moulding'],'U  Body, upper moulding (U01 to U77). Seen from the four corners, pulled apart',.45,V4+[(0,-.35,1),(0,.6,-1)]))
    P.append(page(['body_lower_moulding'],'L  Body, lower moulding (L01 to L59)',.5,V4+[(.3,-1,-1.2),(0,-.2,1)]))
    P.append(page(['door_outer'],'D  Door skin',.35,[(1,-.3,.1),(-1,-.3,.1)]).crop((0,0,2480,1110)));P.append(page(['door_inner_card'],'C  Door inner card',.35,[(1,-.3,.1),(-1,-.3,.1)]).crop((0,0,2480,1110)))
    P.append(page(['belt_strip'],'T  Belt strip',.35,[(.6,-1,1.4),(-.6,1,1.4)]).crop((0,0,2480,1110)));P.append(page(['parcel_shelf'],'S  Parcel shelf',.3,[(0,.6,1),(0,-.4,1)]).crop((0,0,2480,1110)))
    P.append(page(['bumper_front_left','bumper_front_right','bumper_rear_left','bumper_rear_right'],'F  Bumpers',.1,[(.5,-1,1),(.5,1,1)]).crop((0,0,2480,1110)));P.append(page(['seal_windscreen','seal_side_window_right','seal_rear_window','seal_door_window'],'G  Window seals (TPU)',.25,[(1,-.8,.5),(-1,.8,.5)]).crop((0,0,2480,1110)))
    P.append(page(['chassis_frame','chassis_brackets','motor_plate'],'M  Display chassis, NOT for driving',.35,[(1,-1,.8),(-1,1,.8)]).crop((0,0,2480,1110)));P.append(page(['seat_frame','seat_base_cushion','seat_back_cushion'],'M  Display seat',.35,[(1,-1,.6),(-1,1,.6)]).crop((0,0,2480,1110)))
    P[0].save(OUT+'/print/PIECE_MAP.pdf',save_all=True,append_images=P[1:],resolution=210,quality=88);[p.resize((p.width//2,p.height//2)).save(f'{W}/map{i}.png') for i,p in enumerate(P)]
    SH={'body paint':'PETG or ASA','rubber':'TPU 95A','bumper rubber':'TPU 95A','amber lens':'clear or amber PETG','red lens':'red PETG','red vinyl':'any, 5 percent infill','clear polycarbonate 3 mm':'clear PETG (pattern only)','tyre':'TPU or any (display)'}
    with open(OUT+'/print/MANIFEST.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('id,part,file,copies,size_x,size_y,size_z,volume_cm3,support_area_cm2,number_engraved,suggested_material,use'.split(','))
        for r in R:w.writerow([r['id'],r['part'],r['file'],3 if r['part'].startswith('wheel_') else 2 if r['part']=='front_spring_left' else 2 if r['part']=='pedal_brake' and False else 3 if r['part']=='pedal_brake' else 1,r['x'],r['y'],r['z'],r['cm3'],r['supports_cm2'],'yes' if r['engraved'] else 'no',SH.get(r['material'],'PETG'),'real build' if r['file'].startswith('1') else 'display only'])
    print(len(P),'pages')
