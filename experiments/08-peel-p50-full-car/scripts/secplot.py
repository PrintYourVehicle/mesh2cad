import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
b=obj(BODY[0]);h=obj(BODY[1]);d=obj(BODY[2]);u=obj('body_a_LODS0 carPaint_003');i=obj('pillarTrim_a_LODS0 metal_emboss|pillartrim_a')
print(b.bounds,h.bounds,d.bounds)
def sec(ax,m,o,n,ij,c):
    s=m.section(plane_origin=o,plane_normal=n)
    if s is None:return
    for e in s.entities:
        p=s.vertices[e.points];ax.plot(p[:,ij[0]],p[:,ij[1]],c,lw=.8)
L=[((x,0,0),(1,0,0),(1,2),f'x={x}') for x in(0,150,300,-300,420,-420)]+[((0,y,0),(0,1,0),(0,2),f'y={y}') for y in(-620,-560,-480,-380,-250,-100,50,200,400,520,600,660)]+[((0,0,z),(0,0,1),(0,1),f'z={z}') for z in(170,200,260,340,390,430,500,580,640,680,720,780,900,1050,1150,1200)]
fig,ax=plt.subplots(6,6,figsize=(48,44));ax=ax.ravel()
for a,(o,n,ij,t) in zip(ax,L):
    for m,c in((b,'k'),(h,'m'),(d,'b'),(u,'g'),(i,'r')):sec(a,m,o,n,ij,c)
    a.set_title(t,fontsize=26);a.set_aspect('equal');a.grid(alpha=.4)
plt.tight_layout();plt.savefig(W+'/secs.png',dpi=50)
