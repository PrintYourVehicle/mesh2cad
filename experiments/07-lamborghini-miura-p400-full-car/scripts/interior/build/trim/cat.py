import sys
from PIL import Image
*a,o=sys.argv[1:]
A=[Image.open(f if f.endswith('.png') else f'/root/work/parts/trim/{f}/sheet.png') for f in a];w=sum(i.width for i in A);O=Image.new('RGB',(w,max(i.height for i in A)),'white');x=0
for i in A:O.paste(i,(x,0));x+=i.width
s=min(1,2400/w);O.resize((int(w*s),int(O.height*s)),Image.LANCZOS).save(o)
