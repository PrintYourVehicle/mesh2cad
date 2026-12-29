import glob,os
from PIL import Image
F=[f for p in('paint','lines','zebra','silver') for f in sorted(glob.glob(os.path.expanduser(f'~/w/final/2_character_lines/{p}_*.jpg')))]
n=5;w,h=768,480;g=8;r=-(-len(F)//n);W=Image.new('RGB',(n*w+(n+1)*g,r*h+(r+1)*g),(17,18,22))
for k,f in enumerate(F): W.paste(Image.open(f).resize((w,h),Image.LANCZOS),(g+k%n*(w+g),g+k//n*(h+g)))
W.save(os.path.expanduser('~/w/final/character_lines_overview.jpg'),quality=90);print(len(F),W.size)
