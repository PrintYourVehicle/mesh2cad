import sys;sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../../skills/mesh-to-subd-nurbs/scripts'));sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import json,large_faces as LF
c=json.load(open(W+'/skin2.json'));c['P']=np.array(c['P']).tolist()
N,S_,w=LF.split(c,.03);print(len(N),'nets',[n.shape[:2] for n in N],len(S_),'single',w);print(LF.write(N,S_,W+'/skin_outer.step',.05))
import pickle;pickle.dump((N,S_),open(W+'/skin_nets.pkl','wb'))
