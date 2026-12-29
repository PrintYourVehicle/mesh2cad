"""Labelled comparison sheets from the rendered frames."""
import os,sys,shutil
from PIL import Image,ImageDraw,ImageFont
H=os.path.expanduser('~/w/');O=H+'final/';FT=lambda s,w='Regular':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
for d in('1_mesh_to_nurbs','2_character_lines','3_flagged_spots'): os.makedirs(O+d,exist_ok=True)
fr=lambda n:Image.open(H+f'fr/{n}.png').convert('RGB')
def bar(W,title,sub,right='Lamborghini Miura P400  ·  mesh2cad experiment 07'):
    B=Image.new('RGB',(W,150),(17,18,22));d=ImageDraw.Draw(B);d.rectangle((0,0,12,150),fill=(240,120,24));d.text((44,26),title,font=FT(46,'SemiBold'),fill=(240,240,240))
    assert d.textlength(sub,FT(29))<W-90,(sub,d.textlength(sub,FT(29)),W)
    d.text((44,92),sub,font=FT(29),fill=(165,168,175));w=d.textlength(right,FT(29))
    if d.textlength(title,FT(46,'SemiBold'))+w<W-160: d.text((W-w-44,38),right,font=FT(29),fill=(165,168,175))
    return B
def pill(im,head,sub):
    d=ImageDraw.Draw(im,'RGBA');w=max(d.textlength(head,FT(36,'SemiBold')),d.textlength(sub,FT(24)));d.rounded_rectangle((24,24,24+w+48,24+(100 if sub else 68)),12,fill=(22,23,27,235));d.text((48,34),head,font=FT(36,'SemiBold'),fill=(245,245,245))
    if sub: d.text((48,82),sub,font=FT(24),fill=(175,178,185))
    return im
def sheet(out,items,n,title,sub,crop=None):
    I=[]
    for f,h,s in items:
        i=fr(f)
        if crop: i=i.crop(crop)
        I.append(pill(i,h,s))
    w,h=I[0].size;g=6;r=(len(I)+n-1)//n;W=Image.new('RGB',(n*w+(n-1)*g,r*h+(r-1)*g+150),(17,18,22))
    for k,i in enumerate(I): W.paste(i,(k%n*(w+g),k//n*(h+g)))
    W.paste(bar(W.width,title,sub),(0,W.height-150));W.save(O+out+'.jpg',quality=92,subsampling=0);print(out,W.size)
ST=[('1tri','1 · Game mesh','triangles; pink = its own fold edges'),('2cage','2 · Quad cage','pink = the rows that hold the lines; black = where panels are cut'),('3nurbs','3 · NURBS surface','dark lines = edges of the B-spline faces'),('4car','4 · Finished car','with lights, glass, trim and interior')]
def main():
    for k,(v,t) in enumerate(dict(front34='Front three-quarter',rear34='Rear three-quarter',side='Side',top='From above',nose='Nose and bonnet',headlight='Headlight and fender corner',haunch='Rear haunch',tail='Tail').items(),1):
        sheet(f'1_mesh_to_nurbs/{k:02d}_{v}_stages',[(f'c_{v}_{a}',b,c) for a,b,c in ST],2,t+': triangles to quads to NURBS','Same camera in all four. 31,272 triangles, 1,908 quads in the outer skin, 307 B-spline faces. Wheels are set dressing, not part of the rebuild.' if v not in('nose','headlight') else 'Same camera in all four. The pink line is followed from the nose edge, round the corner and over the fender.')
    for v,xs,k in(('front34',(.30,.54,.76),9),('side',(.27,.50,.73),10)):       # one car, four stages, cut by slanted lines
        I=[fr(f'c_{v}_{a}') for a,_,_ in ST];w,h=I[0].size;W=I[0].copy();S=2
        for i,x in zip(I[1:],xs):
            m=Image.new('L',(w*S,h*S),0);ImageDraw.Draw(m).polygon([((x*w+90)*S,0),(w*S,0),(w*S,h*S),((x*w-90)*S,h*S)],fill=255);W.paste(i,(0,0),m.resize((w,h),Image.LANCZOS))
        L=Image.new('RGBA',(w*S,h*S),(0,0,0,0));d=ImageDraw.Draw(L)
        for x in xs: d.line([((x*w+90)*S,0),((x*w-90)*S,h*S)],fill=(255,255,255,255),width=5)
        L=L.resize((w,h),Image.LANCZOS);W.paste(L,(0,0),L);d=ImageDraw.Draw(W);e=(0,)+xs+(1,)
        for j,t in enumerate(('Game mesh','Quad cage','NURBS','Finished car')):
            c=(e[j]+e[j+1])/2*w+72;f=FT(30,'SemiBold');tw=d.textlength(t,f);c=min(c,w-tw/2-24);d.rounded_rectangle((c-tw/2-18,40,c+tw/2+18,92),10,fill=(22,23,27));d.text((c-tw/2,47),t,font=f,fill=(245,245,245))
        Z=Image.new('RGB',(w,h+150));Z.paste(W,(0,0));Z.paste(bar(w,'One car, four stages','The same view cut into four. Pink marks the body lines in the first three. The wheels are set dressing.'),(0,h));Z.save(O+f'1_mesh_to_nurbs/{k:02d}_{v}_four_stages_in_one.jpg',quality=93,subsampling=0)
    import glob
    for f in sorted(glob.glob(H+'fr/b*_*.png')):
        n=os.path.basename(f)[:-4];p,r=n.split('_',1);p=dict(b='paint',bl='lines',bz='zebra',bc='silver')[p];Image.open(f).convert('RGB').save(O+f'2_character_lines/{p}_{r}.jpg',quality=94,subsampling=0)
    A,B='Experiment 6','Experiment 7'
    sheet('3_flagged_spots/01_nose_to_fender_line_cages',[('f_expert_1cage6',A,'pink creases stop at the headlight'),('f_expert_2cage7',B,'pink rows run on without a break')],2,'The line the expert marked: nose to fender','In 6 the crease left the nose and came back over the fender. In 7 it is one pair of cage rows from nose to tail. Black = where openings are cut.')
    sheet('3_flagged_spots/02_nose_to_fender_line_surface',[('f_expert_p6',A,'painted'),('f_expert_p7',B,'painted'),('f_expert_z6',A,'zebra'),('f_expert_z7',B,'zebra')],2,'Nose to fender: the surface','Same camera and light. The stripes over the fender flow more evenly in 7; the bonnet still has bumps.')
    sheet('3_flagged_spots/03_fender_lip',[('f_lip_p6',A,'painted'),('f_lip_p7',B,'painted'),('f_lip_z6',A,'zebra'),('f_lip_z7',B,'zebra')],2,'Fender lip','In 6 the arch edge was plain. In 7 the rolled lip of the original is back, and the highlight follows it round the arch.')
    sheet('3_flagged_spots/04_headlight_outline',[('f_hl_on_g','Game mesh','52 points; up to 2.8 mm off an ellipse'),('f_hl_on_cage6',A+' cage','13 points; up to 10.8 mm off'),('f_hl_on_p6',A+' surface','up to 5.9 mm off'),('f_hl_on_p7',B+' surface','up to 1.2 mm off')],2,'Headlight opening against a true ellipse','Looking square onto the opening. Blue = the best-fitting ellipse for that opening edge. Lamp parts removed.')
    sheet('3_flagged_spots/05_centre_recess',[('f_recess_c0','Game mesh',''),('f_recess_c6',A,''),('f_recess_c7',B,'')],3,'Recess in the centre of the nose','Satin silver under the same light. The raised rim round the vents in the game mesh is still missing in 7.')
    sheet('3_flagged_spots/06_panel_gaps_zebra',[('f_gap_z6',A,'front fender to door'),('f_gap_z7',B,'front fender to door'),('f_gapr_z6',A,'door to rear haunch'),('f_gapr_z7',B,'door to rear haunch')],2,'Stripes across the panel gaps','In 7 both sides of a gap come from one surface, so the stripes carry on across it.')
    sheet('3_flagged_spots/07_bonnet_crease_too_soft',[('f_bonnet_c0','Game mesh','crease about 14°'),('f_bonnet_c6',A,'about 9°'),('f_bonnet_c7',B,'about 7°')],3,'Still wrong: the bonnet crease is too soft','The crease beside the fender, from the vent to the windscreen. Experiment 7 has no cage row on it, so about half of it was smoothed away.')
    shutil.copy(H+'out/fold_chart.png',O+'3_flagged_spots/08_line_sharpness_chart.png')
if __name__=='__main__': main()
