"""README pictures."""
import numpy as np,viz,showp,json,sys
from PIL import Image,ImageDraw,ImageFont
B=['front_clam','cabin','rear_clam','tail_panel','door_left','door_right','sill_left','sill_right'];ft=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
def p7(): return showp.parts([f'out/panels/{n}.npz' for n in B])
def p6():
    o=[]
    for n in B: X,T,_,_=viz.limit(f'out/{n}_06.json',4);o.append((X,T,viz.split_normals(X,T,12)))
    return o
P7=p7();P6=p6();OR=[(.80,.36,.06)]*8
viz.CAMS.update(hero=((4300,-4700,1650),(150,-350,430),27),cf=((3300,-4300,1500),(330,-700,450),25),cs=((5600,-900,1150),(700,-350,430),30),cr=((3700,4700,1700),(200,700,470),26),ct=((900,-4300,2600),(200,-1300,500),26),hl=((1700,-3500,1300),(600,-1800,420),16))
def sheet(out,views,mode='zebra',s=(1000,660)):
    W=Image.new('RGB',(2*s[0],len(views)*s[1]));d=ImageDraw.Draw(W)
    for r,v in enumerate(views):
        for k,(p,n) in enumerate(((P6,'Experiment 6'),(P7,'Experiment 7'))):
            W.paste(viz.render(p,viz.camera(v,*s),mode=mode,stripes=22,cols=OR),(s[0]*k,s[1]*r));d.text((s[0]*k+20,s[1]*r+16),n,fill=(255,255,255),font=ft(24))
    W.save(out)
viz.render(P7,viz.camera('hero',1800,1000),mode='shade',cols=OR,out='img/01_hero.png')
sheet('img/02_zebra_06_vs_07.png',['cf','cs','cr']);sheet('img/03_front_06_vs_07.png',['ct','hl'],'shade');sheet('img/04_front_zebra_06_vs_07.png',['ct','hl'])
