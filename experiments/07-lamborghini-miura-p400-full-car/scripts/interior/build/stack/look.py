from itk import *
import glob,os
for f in sorted(glob.glob('/root/work/src/*.obj')):
    n=os.path.basename(f)[:-4]
    if any(k in n for k in ['CenterStack','fuel','hour','minute','second_a','oil','volt','water']):
        m=load(n); print('##',n); describe(m)
