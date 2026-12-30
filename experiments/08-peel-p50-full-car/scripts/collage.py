"""The share picture: NURBS first, then how it was made, then what comes out. args: logo.png out.png"""
import sys
from PIL import Image,ImageDraw,ImageFont,ImageOps
R=__import__('os').environ.get('P50_WORK','work')+'/r/';W_,H_=3200,2400;BG=(12,15,21);CARD=(24,29,38)
S=Image.new('RGB',(W_,H_),BG);D=ImageDraw.Draw(S);F=lambda s,b=True:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
def wide(a,w):
    if a.width>=w:return a
    import numpy as np
    from PIL import ImageFilter
    q=np.asarray(a);e=(w-a.width)//2+1;l=np.asarray(Image.fromarray(q[:,2:26].mean(1,keepdims=True).astype('uint8')).resize((e,a.height)));r=np.asarray(Image.fromarray(q[:,-26:-2].mean(1,keepdims=True).astype('uint8')).resize((e,a.height)))
    o=np.concatenate([l,q,r],1).astype(float);b=np.asarray(Image.fromarray(o.astype('uint8')).filter(ImageFilter.GaussianBlur(26))).astype(float);x=np.arange(o.shape[1]);m=np.clip((np.maximum(e-x,x-(e+a.width))+60)/60,0,1)[None,:,None];return Image.fromarray((o*(1-m)+b*m).astype('uint8'))
def put(n,box,label=None,cy=.5,zoom=1.,cx=.5):
    x,y,w,h=box;a=Image.open(R+n+'.png').convert('RGB');k=h/a.height*zoom;a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS);a=wide(a,w);l=int((a.width-w)*cx);t=int((a.height-h)*cy);a=a.crop((l,t,l+w,t+h))
    m=Image.new('L',(w,h),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),26,fill=255);S.paste(a,(x,y),m)
    if label:
        f=F(34);tw=D.textlength(label,font=f);D.rounded_rectangle((x+22,y+h-80,x+22+tw+40,y+h-22),16,fill=BG);D.text((x+42,y+h-72),label,font=f,fill=(235,242,250))
L=Image.open(sys.argv[1]).convert('RGBA').split()[3];k=150/L.height;L=L.resize((round(L.width*k),150),Image.LANCZOS);S.paste((255,255,255),(60,45),L)
D.text((280,42),'PEEL P50',font=F(92),fill=(255,255,255));D.text((284,150),'Rebuilt as full-size NURBS CAD, from a game mesh to parts you can make',font=F(40,False),fill=(150,190,225))
t='115 parts  |  1:1 scale  |  473 print files';D.text((W_-60-D.textlength(t,font=F(40)),158),t,font=F(40),fill=(90,205,245))
g=24;x0=60;w=W_-120;y=235
put('surf_hero',(x0,y,1860,1050),'NURBS surfaces with their patch lines',.5,1.0);xr=x0+1860+g;wr=w-1860-g
put('surf_hero_rear',(xr,y,wr,(1050-g)//2),'From behind',.5);put('front_left',(xr,y+(1050-g)//2+g,wr,1050-(1050-g)//2-g),'Finished car',.5)
y+=1050+g;c=(w-3*g)//4;h=470
for i,(n,t) in enumerate((('surf_mesh','1  Game mesh'),('surf_cage','2  Quad cage'),('surf_skin','3  NURBS skin'),('surf_zebra','4  Zebra stripes'))):put(n,(x0+i*(c+g),y,c,h),t,.5,1.0)
y+=h+g;h=H_-y-60
for i,(n,t) in enumerate((('chassis','Weldable chassis'),('cutaway','Interior'),('print_pieces','200 mm print pieces'),('buck','Plywood buck'))):put(n,(x0+i*(c+g),y,c,h),t,.5)
S.save(sys.argv[2],optimize=True);S.save(sys.argv[2][:-3]+'jpg',quality=92)
