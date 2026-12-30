import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *;from rq import *;import json,colorsys
def pv(names,views,out,cols=3,size=(900,750),zoom=1.2,op={},colr=None):
    s=Scene(size)
    for i,n in enumerate(names):
        m=trimesh.load(f'{W}/parts/{n}.stl');m.merge_vertices();s.add(m.vertices,m.faces,(colr or {}).get(n) or colorsys.hsv_to_rgb((i*.381)%1,.45,.9),op=op.get(n,1),feat=25)
    sheet([s.shot(v,up=(0,1,0) if v[0]==0 and v[1]==0 else (0,0,1),zoom=zoom) for v in views],cols,f'{W}/{out}.png')
if __name__=='__main__':
    pv(sys.argv[2].split(','),eval(sys.argv[3]) if len(sys.argv)>3 else [(1,-1.2,.5),(-1,-1.2,.5),(-1,1.2,.5),(1,-1,-.8),(-1,-1,-.8),(1,1,1.2)],sys.argv[1])
