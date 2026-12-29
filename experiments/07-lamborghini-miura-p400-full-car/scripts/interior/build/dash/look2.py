from itk import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(7,2,figsize=(20,36))
for j,(sg,pc) in enumerate(((1,1),(-1,0))):
    m=load('dashPad_a.blkleather_mgl');m2=load('dashStructure_a.blkleather_mgl')
    for i,x in enumerate((104,150,220,350,500,620,690)):
        a=ax[i,j]
        for q,c in ((m,'k.-'),(m2,'r.-')):
            for p in section(q,(sg*x,0,0),(1,0,0)):a.plot(p[:,1],p[:,2],c,ms=4,lw=1)
        a.set_ylim(480,630);a.set_xlim(-625,-235);a.set_aspect('equal');a.set_title(f'x={sg*x}');a.grid(alpha=.3)
f.tight_layout();f.savefig('l2.png',dpi=55)
m=load('dashPad_a.blkleather_mgl')
r=[]
for c,ds in (((165,-520,590),[(.9,.6,.8),(-.5,1,.5),(0,0,1)]),((-165,-520,590),[(-.9,.6,.8),(.5,1,.5),(0,0,1)]),((690,-380,570),[(.4,1,.6),(-1,.6,.5),(.8,-.6,.5)]),((-690,-380,570),[(-.4,1,.6),(1,.6,.5),(-.8,-.6,.5)])):
    E=[(m.vertices[e],(.1,.2,.7),.5) for e in m.edges_unique]
    r.append([ras.render([(m.vertices,m.faces,(.8,.7,.5))],d,(700,520),lines=E,two_sided_tint=True,crop=(c,260)) for d in ds])
ras.tile(r).save('l3.png')
