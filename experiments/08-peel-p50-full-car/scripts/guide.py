"""The build guide: one HTML file made of fixed A4 pages, printed to PDF by Chrome. args: logo.png"""
import os,sys,json,re,glob,base64,subprocess,html
import numpy as np
from PIL import Image
B=__import__('os').environ.get('P50_HOME','.');W=B+'/work';G=W+'/g';Q=W+'/gq';OUT=B+'/out/guide';os.makedirs(Q,exist_ok=True);os.makedirs(OUT,exist_ok=True)
CARD=(243,245,248);LOGO=sys.argv[1] if len(sys.argv)>1 else W+'/pyv.png'
J={os.path.basename(f)[:-5]:json.load(open(f)) for f in sorted(glob.glob(W+'/parts/*.json'))}
def prep(n,bg=CARD,wmax=1500,src=None,crop=True,q=88,dark=0,keep=False):
    """trim, fade the shadow out at the picture edge, put on the card colour. returns path, size, labels"""
    f=src or f'{G}/{n}.png';o=f'{Q}/{os.path.basename(f)[:-4]}.jpg';a=Image.open(f);L=[]
    if os.path.exists(f[:-3]+'json') and src is None:L=json.load(open(f[:-3]+'json'))
    if a.mode=='RGBA' and a.getextrema()[3][0]<255:
        p=np.asarray(a).astype(float);al=p[...,3]/255;h,w=al.shape;y,x=np.mgrid[0:h,0:w];sh=al<.97;kk=np.argwhere(p[...,3]>247);(ya,xa),(yb,xb)=(kk.min(0),kk.max(0)) if len(kk) else ((0,0),(h-1,w-1));m=.035*max(w,h);X0,X1,Y0,Y1=max(0,xa-m),min(w-1,xb+m),max(0,ya-m),min(h-1,yb+m);e=np.minimum(np.minimum(x-X0,X1-x)/(w*.16),np.minimum(y-Y0,Y1-y)/(h*.16)).clip(0,1);e=e*e*(3-2*e);al=np.where(sh,((al-.05)/.95).clip(0,1)*e*.8,al);k=np.argwhere(p[...,3]>247)
        if crop and len(k):
            y0,x0=k.min(0);y1,x1=k.max(0);m=int(.035*max(w,h));y0,x0,y1,x1=max(0,y0-m),max(0,x0-m),min(h,y1+m),min(w,x1+m)
        else:y0,x0,y1,x1=0,0,h,w
        (keep and Image.fromarray(np.dstack([p[...,:3],al*255]).astype('uint8')[y0:y1,x0:x1]).save(f'{Q}/{n}_t.png'));r=p[...,:3]*al[...,None]+np.array(bg)*(1-al[...,None]);a=Image.fromarray(r.astype('uint8')[y0:y1,x0:x1]);L=[[t,(u*w-x0)/(x1-x0),(v*h-y0)/(y1-y0)] for t,u,v in L]
    a=a.convert('RGB')
    if dark:
        from PIL import ImageFilter,ImageOps
        a=ImageOps.autocontrast(a.convert('L').filter(ImageFilter.MinFilter(dark))).convert('RGB')
    if a.width>wmax:a=a.resize((wmax,round(a.height*wmax/a.width)),Image.LANCZOS)
    a.save(o,quality=q);return o,a.size,L
def img(n,h=None,w=None,cls='',cap=None,**k):
    o,s,_=prep(n,**k);st=(f'height:{h}mm;' if h else '')+(f'width:{w}mm;' if w else '');return f'<figure class="f {cls}"><div class="pic" style="{st}"><img src="file://{o}"></div>'+(f'<figcaption>{cap}</figcaption>' if cap else '')+'</figure>'
def call(n,h,w=182,cap=None,fs=3.05,side=None):
    """picture with names down both sides and lines to the parts"""
    o,(iw,ih),L=prep(n);side=side or (36 if L else 0);k=min((w-2*side)/iw,(h-4)/ih);pw,ph=iw*k,ih*k;x0,y0=(w-pw)/2,(h-ph)/2;S=''
    for lf in(1,0):
        q=sorted([l for l in L if (l[1]<.5)==bool(lf)],key=lambda l:l[2])
        if not q:continue
        ys=[y0+l[2]*ph for l in q];gap=8.4
        for _ in range(60):
            for i in range(1,len(ys)):
                d=gap-(ys[i]-ys[i-1])
                if d>0:ys[i]+=d/2;ys[i-1]-=d/2
            ys=[min(max(y,5),h-5) for y in ys]
        for l,y in zip(q,ys):
            ax,ay=x0+l[1]*pw,y0+l[2]*ph;tx=side-2 if lf else w-side+2;ws=l[0].split();rows=[''];lim=int(side/fs*1.72)
            for z in ws:
                if len(rows[-1])+len(z)+1>lim and rows[-1]:rows.append('')
                rows[-1]=(rows[-1]+' '+z).strip()
            S+=f'<path d="M{tx:.1f} {y:.1f}L{ax:.1f} {ay:.1f}" stroke="#F2561D" stroke-width=".35" fill="none"/><circle cx="{ax:.1f}" cy="{ay:.1f}" r=".9" fill="#F2561D" stroke="#fff" stroke-width=".3"/>'
            for i,z in enumerate(rows):S+=f'<text x="{tx-1.2 if lf else tx+1.2:.1f}" y="{y+1.05+(i-(len(rows)-1)/2)*3.6:.1f}" text-anchor="{"end" if lf else "start"}" font-size="{fs}" font-weight="600" fill="#0D1420">{html.escape(z)}</text>'
    return f'<figure class="f"><div class="pic" style="height:{h}mm;width:{w}mm;position:relative"><img src="file://{o}" style="position:absolute;left:{x0:.1f}mm;top:{y0:.1f}mm;width:{pw:.1f}mm;height:{ph:.1f}mm"><svg style="position:absolute;left:0;top:0" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">{S}</svg></div>'+(f'<figcaption>{cap}</figcaption>' if cap else '')+'</figure>'
def md(t):t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t);return re.sub(r'\[(.+?)\]\((.+?)\)',r'<a href="\2">\1</a>',t)
P=lambda t,c='':f'<p class="{c}">{md(t)}</p>'
UL=lambda *a,c='':f'<ul class="{c}">'+''.join(f'<li>{md(x)}</li>' for x in a)+'</ul>'
OL=lambda *a,s=1:f'<ol start="{s}">'+''.join(f'<li>{md(x)}</li>' for x in a)+'</ol>'
H=lambda t:f'<h2>{t}</h2>'
H3=lambda t:f'<h3>{t}</h3>'
def TB(head,rows,wd=None,c=''):return f'<table class="{c}">'+(('<colgroup>'+''.join(f'<col style="width:{w}%">' for w in wd)+'</colgroup>') if wd else '')+'<tr>'+''.join(f'<th>{md(h)}</th>' for h in head)+'</tr>'+''.join('<tr>'+''.join(f'<td>{md(str(x))}</td>' for x in r)+'</tr>' for r in rows)+'</table>'
TIP=lambda t,k='Tip':f'<div class="tip"><b>{k}</b>{md(t)}</div>'
two=lambda a,b,r='1fr 1fr':f'<div class="two" style="grid-template-columns:{r}"><div>{a}</div><div>{b}</div></div>'
step=lambda n,t,body:f'<div class="step"><span>{n}</span><div><h3>{t}</h3>{body}</div></div>'
PG=[];SEC=[]
def page(body,sec=None,cls=''):PG.append((body,sec,cls))
def section(n,t):SEC.append((n,t,len(PG)+1));return f'<div class="sec"><i>{n}</i><h1>{t}</h1></div>'
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'guide_text.py')).read())
CSS='''@page{size:210mm 297mm;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Inter,sans-serif;color:#18212E;font-size:9.6pt;line-height:1.48;-webkit-print-color-adjust:exact}
.pg{width:210mm;height:297mm;padding:15mm 14mm 17mm;position:relative;overflow:hidden;page-break-after:always;background:#fff}.in{height:265mm;overflow:hidden}
.ft{position:absolute;left:14mm;right:14mm;bottom:7mm;display:flex;justify-content:space-between;align-items:center;font-size:7.4pt;color:#7A8594;border-top:.25mm solid #DDE2E9;padding-top:2mm}.ft img{height:4.4mm;vertical-align:middle;margin-right:2mm}
.sec{display:flex;align-items:center;gap:5mm;margin:0 0 4.5mm}.sec i{font-style:normal;font-weight:800;font-size:15pt;color:#fff;background:#F2561D;min-width:12mm;height:12mm;border-radius:2.6mm;display:flex;align-items:center;justify-content:center}h1{font-size:23pt;letter-spacing:-.02em;line-height:1.1;margin:0;font-weight:800;color:#0D1420}
h2{font-size:13.2pt;margin:5mm 0 1.8mm;letter-spacing:-.01em;color:#0D1420;font-weight:750}h3{font-size:10.4pt;margin:2.6mm 0 .8mm;color:#0D1420}p{margin:0 0 2.2mm}.lead{font-size:11.2pt;color:#3A4657;margin-bottom:3.4mm}ul,ol{margin:0 0 2.4mm;padding-left:5mm}li{margin-bottom:1.05mm}a{color:#0B5CAD;text-decoration:none}
.f{margin:0 0 3mm}.pic{background:#F3F5F8;border-radius:2.6mm;overflow:hidden;display:flex;align-items:center;justify-content:center}.pic img{max-width:100%;max-height:100%;object-fit:contain;display:block}.cover img.x{object-fit:cover}figcaption{font-size:7.9pt;color:#66717F;margin-top:1mm}
table{border-collapse:collapse;width:100%;margin:0 0 3mm;font-size:8.7pt;line-height:1.36}th{background:#0D1420;color:#fff;text-align:left;padding:1.35mm 2mm;font-weight:650}th:first-child{border-radius:1.4mm 0 0 0}th:last-child{border-radius:0 1.4mm 0 0}td{padding:1.25mm 2mm;border-bottom:.2mm solid #DDE2E9;vertical-align:top}tr:nth-child(odd) td{background:#F8F9FB}.sum tr:last-child td{font-weight:700;background:#FDE9E0}
.tip{background:#FDEEE7;border-left:1.2mm solid #F2561D;border-radius:0 2mm 2mm 0;padding:2.1mm 3mm;margin:0 0 3mm;font-size:9pt}.tip b:first-child{display:block;color:#C43E0C;font-size:8pt;text-transform:uppercase;letter-spacing:.05em}.tip b{display:inline}
.two{display:grid;gap:5mm}.g{display:grid;gap:3mm}.g .pic{margin:0}.tool{background:#F3F5F8;border-radius:2.6mm;padding:1.5mm 2.4mm 2.2mm;font-size:7.9pt;line-height:1.34;color:#4A5564}.tool img{width:100%;height:27mm;object-fit:contain;display:block}.tool b{display:block;color:#0D1420;font-size:9pt;margin-bottom:.4mm}.tool em{font-style:normal;color:#C43E0C;font-weight:650}
.part{background:#F3F5F8;border-radius:2mm;padding:1mm 1.8mm 1.4mm;font-size:6.9pt;line-height:1.28;color:#56616F}.part img{width:100%;height:19.5mm;object-fit:contain;display:block}.part b{display:block;color:#0D1420;font-size:7.7pt;line-height:1.2}.part u{text-decoration:none;color:#fff;border-radius:.8mm;padding:0 1.1mm;font-weight:650;font-size:6.3pt}
.step{display:grid;grid-template-columns:9mm 1fr;gap:3mm;margin-bottom:2.4mm}.step>span{background:#0D1420;color:#fff;font-weight:750;border-radius:50%;width:8.4mm;height:8.4mm;display:flex;align-items:center;justify-content:center;font-size:10pt}.step h3{margin-top:1.2mm}
.toc{width:100%}.toc td{background:none!important;font-size:10.4pt;padding:1.75mm 1mm}.toc td:first-child{color:#F2561D;font-weight:800;width:10mm}.toc td:last-child{text-align:right;color:#66717F}
.stat{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin-bottom:4mm}.stat div{background:#0D1420;color:#AEB9C8;border-radius:2.4mm;padding:2.8mm 3.2mm;font-size:7.9pt}.stat b{display:block;color:#fff;font-size:14.5pt;letter-spacing:-.02em;line-height:1.2}
.cover{padding:0;background:linear-gradient(175deg,#EEF2F6 0%,#DCE4EC 58%,#C9D4DF 100%)}.cover .in{height:297mm}.chk li{list-style:none;margin-left:-5mm;padding-left:6.4mm;position:relative;margin-bottom:1.5mm}.chk li:before{content:"";position:absolute;left:0;top:.7mm;width:3.3mm;height:3.3mm;border:.4mm solid #0D1420;border-radius:.7mm}
'''
def build():
    lo=Image.open(LOGO).convert('RGBA');lo.save(Q+'/logo.png');wh=Image.new('RGBA',lo.size,(255,255,255,255));wh.putalpha(lo.split()[3]);wh.save(Q+'/logo_w.png');X=''
    toc='<table class="toc">'+''.join(f'<tr><td>{n}</td><td><a href="#p{p}" style="color:inherit">{t}</a></td><td>{p}</td></tr>' for n,t,p in SEC)+'</table>'
    cur=''
    for i,(b,s,c) in enumerate(PG,1):
        cur=s or next((t for n,t,p in SEC if p==i),cur);X+=f'<div class="pg {c}" id="p{i}"><div class="in">{b.replace("@@TOC@@",toc)}</div>'+('' if 'cover' in c else f'<div class="ft"><span><img src="file://{Q}/logo.png">Peel P50 build guide</span><span>{cur}</span><span>{i}</span></div>')+'</div>'
    js='<script>window.onload=()=>{let r=[];document.querySelectorAll(".pg").forEach((p,i)=>{const n=p.querySelector(".in");const c=n.lastElementChild?Math.max(...[...n.children].map(e=>e.getBoundingClientRect().bottom)):0;r.push((i+1)+":"+Math.round((n.getBoundingClientRect().bottom-c)/3.78))});document.title="FREE "+r.join(" ")}</script>'
    open(W+'/guide.html','w').write(f'<!doctype html><meta charset=utf-8><title>Peel P50 build guide</title><style>{CSS}.cov .pic img{{object-fit:cover!important;width:100%!important;height:100%!important}}.big .tool img{{height:38mm}}</style>{X}'+js)
    ch=['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--allow-file-access-from-files','--virtual-time-budget=20000'];d=subprocess.run(ch+['--dump-dom','file://'+W+'/guide.html'],capture_output=True,text=True).stdout;m=re.search(r'<title>(FREE[^<]*)',d);print('mm left on each page',m[1] if m else '?')
    open(W+'/guide.html','w').write(f'<!doctype html><html lang=en><meta charset=utf-8><title>Peel P50 build guide, PYV</title><style>{CSS}.cov .pic img{{object-fit:cover!important;width:100%!important;height:100%!important}}.big .tool img{{height:38mm}}</style>{X}</html>')
    subprocess.run(ch+['--no-pdf-header-footer','--print-to-pdf='+OUT+'/BUILD_GUIDE.pdf','file://'+W+'/guide.html'],capture_output=True);print(len(PG),'pages',os.path.getsize(OUT+'/BUILD_GUIDE.pdf')//1000,'kB')
build()
