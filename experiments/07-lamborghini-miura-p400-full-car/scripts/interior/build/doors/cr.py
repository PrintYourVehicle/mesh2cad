from common import *
import sys,json as J
def crops(f,cs,out,d=(-1,0,0),size=(800,560)):
    c=Cage.of(J.load(open(f)));X,Tri,L=cage_lines(c);M=[(X,Tri,(.72,.72,.75))];rows=[]
    for w in cs:
        ce=((690,w[0],w[1]),w[2]);rows.append([ras.render(M,d,size,crop=ce,two_sided_tint=True),ras.render(M,d,size,crop=ce,lines=L,two_sided_tint=True),ras.render(M,d,size,crop=ce,mode='zebra')])
    ras.tile(rows).save(out)
if __name__=='__main__':
    crops(sys.argv[1],eval(sys.argv[2]),sys.argv[3],eval(sys.argv[4]) if len(sys.argv)>4 else (-1,0,0))
