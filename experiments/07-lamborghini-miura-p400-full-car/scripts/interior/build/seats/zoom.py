from src import *
import pickle,sys
def zoom(cs,t,o,vs,size=(760,620)):
    r=[]
    for v,c,w in vs:
        im=[]
        S=[cage_lines(c_,3) for c_ in cs];L=[l for _,_,q in S for l in q];cols=[(.72,.72,.75),(.85,.72,.5),(.6,.7,.6)]
        M=[(X,T,cols[i%3]) for i,(X,T,_) in enumerate(S)]
        r.append([ras.render([(t.vertices,t.faces,(.82,.66,.45))],v,size,crop=(c,w)),ras.render(M,v,size,crop=(c,w),two_sided_tint=True),ras.render(M,v,size,crop=(c,w),lines=L),ras.render(M,v,size,crop=(c,w),mode='zebra')])
    ras.tile(r).save(o)
if __name__=='__main__':
    f,_=pickle.load(open('skin.pkl','rb'));tgt,_=pickle.load(open('t.pkl','rb'))
    zoom([f],tgt,'z.png',[((.6,-.9,.6),(CX+140,-150,170),260),((.5,-.8,.5),(CX+150,480,500),260),((.8,.8,.5),(CX+150,500,480),260),((1,-.2,.35),(CX+210,180,170),420)])
