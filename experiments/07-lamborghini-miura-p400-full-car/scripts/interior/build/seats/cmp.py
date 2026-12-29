from src import *
import pickle,sys
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
def cmpx(c,tgt,out,xs=(0,100,120,160,190,215)):
    X,Tri,*_=limit(c,4);S=trimesh.Trimesh(X,Tri,process=False);f,ax=plt.subplots(2,len(xs),figsize=(5*len(xs),10))
    for j,x in enumerate(xs):
        for i,(a0,b0,a1,b1) in enumerate(((430,540,400,575),(-215,-110,95,220))):
            a=ax[i,j]
            for m,col,lw in((tgt,'0.6',3),(S,'C0',1)):
                for s in section(m,(CX+x,0,0),(1,0,0)):a.plot(s[:,1],s[:,2],c=col,lw=lw)
            a.set_xlim(a0,b0);a.set_ylim(a1,b1);a.set_aspect('equal');a.set_title(str(x));a.grid()
    f.tight_layout();f.savefig(out,dpi=60)
if __name__=='__main__':
    f,_=pickle.load(open('skin.pkl','rb'));tgt,_=pickle.load(open('t.pkl','rb')) if os.path.exists('t.pkl') else (None,0);cmpx(f,tgt,'cmp.png')
