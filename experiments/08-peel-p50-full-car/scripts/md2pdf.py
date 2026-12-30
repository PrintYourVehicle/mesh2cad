"""Small markdown to PDF: headings, paragraphs, lists, tables, pictures, bold, code."""
import sys,re,os
from reportlab.lib.pagesizes import A4
from reportlab.platypus import *
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.lib import colors as C
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
D='/usr/share/fonts/truetype/dejavu/';[pdfmetrics.registerFont(TTFont(n,D+f)) for n,f in(('S','DejaVuSans.ttf'),('SB','DejaVuSans-Bold.ttf'),('M','DejaVuSansMono.ttf'))];pdfmetrics.registerFontFamily('S',normal='S',bold='SB',italic='S',boldItalic='SB')
INK=C.HexColor('#16202b');b=PS('b',fontName='S',fontSize=9.4,leading=13.6,textColor=INK,spaceAfter=5);H=[PS('h1',parent=b,fontName='SB',fontSize=22,leading=27,spaceAfter=10),PS('h2',parent=b,fontName='SB',fontSize=14.5,leading=19,spaceBefore=13,spaceAfter=5,keepWithNext=1),PS('h3',parent=b,fontName='SB',fontSize=11,leading=15,spaceBefore=8,spaceAfter=3,keepWithNext=1)];cell=PS('c',parent=b,fontSize=8.2,leading=11,spaceAfter=0)
def inl(t):
    t=t.replace('&','&amp;').replace('<','&lt;');t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t);return re.sub(r'`(.+?)`',r'<font name="M" size="8.4">\1</font>',t)
def conv(src,dst,foot):
    base=os.path.dirname(src);L=open(src).read().split('\n');S=[];i=0;W=A4[0]-104
    while i<len(L):
        l=L[i]
        if l.startswith('#'):n=len(l)-len(l.lstrip('#'));S.append(Paragraph(inl(l[n:].strip()),H[n-1]))
        elif l.startswith('!['):
            f=os.path.join(base,re.search(r'\((.+?)\)',l)[1]);from PIL import Image as I;w,h=I.open(f).size;k=min(W/w,330/h);S+=[Image(f,w*k,h*k),Spacer(1,7)]
        elif l.startswith('|'):
            R=[]
            while i<len(L) and L[i].startswith('|'):
                if not re.match(r'^\|[-| :]+\|$',L[i]):R.append([Paragraph(inl(c.strip()),cell) for c in L[i].strip().strip('|').split('|')])
                i+=1
            n=len(R[0]);m=[max(len(r[j].text) if r[j].text else 1 for r in R)**.62 for j in range(n)];t=Table(R,[W*x/sum(m) for x in m],repeatRows=1);t.setStyle([('BACKGROUND',(0,0),(-1,0),C.HexColor('#e6ecf1')),('LINEBELOW',(0,0),(-1,-1),.4,C.HexColor('#c4ced6')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),3.5),('BOTTOMPADDING',(0,0),(-1,-1),3.5)]);S+=[t,Spacer(1,8)];continue
        elif re.match(r'^(- |\d+\. )',l):
            k,t=re.match(r'^(-|\d+\.) (.*)',l).groups();S.append(Paragraph(inl(t),PS('l',parent=b,leftIndent=18,bulletIndent=2,spaceAfter=3.2),bulletText='•' if k=='-' else k))
        elif l.strip():S.append(Paragraph(inl(l),b))
        i+=1
    def pg(c,d):c.setFont('S',7);c.setFillColor(C.HexColor('#66727d'));c.drawString(52,28,foot);c.drawRightString(A4[0]-52,28,str(d.page))
    SimpleDocTemplate(dst,pagesize=A4,leftMargin=52,rightMargin=52,topMargin=46,bottomMargin=48,title=foot).build(S,onFirstPage=pg,onLaterPages=pg)
if __name__=='__main__':conv(*sys.argv[1:4])
