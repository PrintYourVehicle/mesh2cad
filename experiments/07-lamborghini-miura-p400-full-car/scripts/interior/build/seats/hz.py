from src import *
import pickle
from zoom import zoom
c,s=pickle.load(open('head.pkl','rb'));P_=np.array(c.P)
for q in c.F:
    Q=P_[q];x=np.roll(Q,1,0)-Q;y=np.roll(Q,-1,0)-Q;a=np.degrees(np.arccos((x*y).sum(1)/np.linalg.norm(x,axis=1)/np.linalg.norm(y,axis=1))).min()
    if a<35:print(round(a,1),(Q-[CX,0,0]).round(1).tolist())
zoom([c],head,'z3.png',[((.3,-.4,.9),(CX+100,645,825),90),((.3,.6,.8),(CX+60,645,835),90)],size=(720,600))
