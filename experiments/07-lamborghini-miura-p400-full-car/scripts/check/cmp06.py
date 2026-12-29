import glob,os,json,numpy as np,viz,showp
from PIL import Image,ImageDraw,ImageFont
P6=[]
for f in sorted(glob.glob('out/*_06.json')):
    X,T,_,_=viz.limit(f,4);p=(X,T,viz.split_normals(X,T,12));P6.append(p)
    if '_left' in f: P6.append((X*[-1,1,1],T[:,::-1],(p[2]*[-1,1,1])[:,::-1]))
A="front_clam_skin door_left_skin door_left_skin_R quarter_left_skin quarter_left_skin_R rear_clam_skin sec_cabin_main sec_door_frame sec_door_frame_R sec_sill_left sec_sill_left_R sec_rear_frame sec_rear_face sec_tail_panel".split()
P7=showp.parts(A);viz.CAMS.update(cf=((3300,-4300,1500),(330,-700,450),25),cs=((5200,-1500,1250),(700,-600,430),26))
W=Image.new('RGB',(2000,1360),(40,40,40));d=ImageDraw.Draw(W);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default(26)
for r,v in enumerate(('cf','cs')):
    for k,(p,n) in enumerate(((P6,'Experiment 6'),(P7,'Experiment 7, in progress'))):
        W.paste(viz.render(p,viz.camera(v,1000,680),stripes=22),(1000*k,680*r));d.text((1000*k+20,680*r+16),n,fill=(255,255,255),font=ft)
W.save('img/cmp06.png')
