from dk import *
r=[]
for k,cs in(('dash_panel_passenger',[((-560,-420,440),130,(-.2,.9,.3)),((-262,-400,500),130,(.3,.9,.2))]),('dash_panel_driver',[((425,-430,430),90,(-.2,.9,.4)),((670,-470,390),90,(0,.7,-.5))])):
    c=Cage.of(json.load(open(f'/root/work/parts/dash/{k}/{k}.json')))
    for p,w,v in cs:r.append(np.asarray(sheet(c,None,'/tmp/x.png',views=(v,),size=(640,480),crop=(p,w))))
from PIL import Image;Image.fromarray(np.hstack(r)).save('cl.png')
