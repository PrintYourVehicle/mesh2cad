"""Whole-car pictures: final.pkl on a set of outer panels.  car.py <out prefix> <panel dir> [view ...]"""
import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *; import rnd, glob, bpy, hashlib
def panel_set(d):
    fs=sorted(glob.glob(d+'/*.step')+glob.glob(d+'/*/*_NURBS_surface.step')); key=hashlib.md5((d+str([os.path.getmtime(f) for f in fs])).encode()).hexdigest()[:8]; c=f'{CACHE}/pset_{key}.pkl'
    if not os.path.exists(c): pickle.dump({os.path.basename(f)[:-5]:tess(read_step(f),.15,.15) for f in fs},open(c,'wb'))
    return pickle.load(open(c,'rb'))
VIEWS={'front34':((.75,-1,.42),(0,0,420),5000),'rear34':((.75,1,.42),(0,0,420),5000),'nose':((.12,-1,.35),(0,-1900,320),1900),'tail':((-.12,1,.1),(0,2100,330),1900),
 'head':((.35,-1,.8),(590,-1800,450),560),'fog':((.2,-1,.12),(560,-1990,240),420),'taill':((.35,1,.2),(620,2120,430),380),'window':((1,-.25,.25),(700,200,740),1250),'screen':((.25,-1,.8),(0,-400,720),1700),
 'corner':((.8,-1,.6),(660,-330,660),420),'louv':((.3,.8,.7),(0,1300,760),1500),'vent':((.1,-.6,1),(200,-1540,450),620),'chin':((0,-1,-.1),(0,-2080,170),1150),'low':((.4,1,-.25),(0,2000,150),1500),'script':((0,1,.1),(0,2150,470),1000),'side':((1,.15,.2),(740,650,700),520),'badge':((1,.1,.1),(870,700,480),220)}
def scene(pset, hide=(), res=(1200,800), samples=16, extra=()):
    rnd.reset(); rnd.setup(res=res,samples=samples,bg=(.62,.65,.7)); ms={k:rnd.mat(k,*v) for k,v in MATS.items()}
    def put(n,V,T,m,ang):
        o=rnd.add(n,V,T,m,True); o.data.set_sharp_from_angle(angle=ang); return o
    for k,(V,T) in panel_set(pset).items(): put(k,V,T,ms['paint'],.6)
    D=pickle.load(open(f'{OUT}/final.pkl','rb'))
    for g,R in D.items():
        if g in hide or g=='roof_vent_cutters': continue
        for k,(V,T,m) in R.items(): put(k,V,T,ms[m],.5)
if __name__=='__main__':
    scene(sys.argv[2],hide=('race_kit',) if 'norace' in sys.argv else ())
    for n in [a for a in sys.argv[3:] if a in VIEWS] or VIEWS: rnd.shot(f'{ROOT}/img/{sys.argv[1]}_{n}.png',*VIEWS[n])
