import sys
from PIL import Image
ims=[]
for n in sys.argv[2:]:
    im=Image.open(f'/root/work/parts/dash/{n}/sheet.png');ims.append(im)
h=max(i.height for i in ims);o=Image.new('RGB',(sum(i.width for i in ims),h),'white');x=0
for i in ims:o.paste(i,(x,0));x+=i.width
s=min(1,2600/o.width);o.resize((int(o.width*s),int(o.height*s)),Image.LANCZOS).save(sys.argv[1])
