from src import *
import pickle,sys
from zoom import zoom
sh,c=pickle.load(open('seat.pkl','rb'));tgt,_=pickle.load(open('t.pkl','rb'))
V=[((.8,-.7,.5),(CX+60,200,320),800),((.75,.8,.5),(CX+60,200,320),800),((-.5,-.8,.6),(CX+170,420,430),300),((.6,.8,.5),(CX+130,500,500),230)]
zoom([sh,c],tgt,'z1.png',V,size=(860,760))
