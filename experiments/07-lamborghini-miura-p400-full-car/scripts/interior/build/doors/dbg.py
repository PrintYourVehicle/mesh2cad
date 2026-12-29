import runpy,sys,numpy as np
sys.argv=['trim.py','t','trim']
g=runpy.run_path('trim.py')
for k in('top','rear'):
    P=g['sides'][k];x,e=g['MX'][k];xr,er=g['measure'](k);s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    d=s[-1]-s if k=='top' else s
    print(k,'d x_raw x e_raw e leather')
    for q in(0,5,10,20,30,40,50,60,80,100,130,160,200):
        i=np.argmin(abs(d-q));print(q,*[round(float(v[i]),1) for v in(xr,x,er,e,g['B'](P))],P[i].round(0))
print()
i0=[i for i,s in enumerate(g['ST']) if s[4]=='tip'][0]
R=[np.array(g['ring'](s)) for s in g['ST']]
for i in range(i0-6,i0+7):
    s=g['ST'][i];a=R[i];dd=np.linalg.norm(a[7]-R[i-1][7]);
    print(i,s[4],s[5],'I',s[0].round(1),'O',s[1].round(1),'xf %.1f xe %.1f'%(s[2],s[3]),'step %.0f'%dd,'dirO',((R[i][4]-R[i-1][4])/np.linalg.norm(R[i][4]-R[i-1][4])).round(3),'dirE',((R[i][7]-R[i-1][7])/dd).round(3),'dirIn',((R[i][0]-R[i-1][0])/np.linalg.norm(R[i][0]-R[i-1][0])).round(3))
V=g['C'].vertices;m=(V[:,2]>800);print(V[m][np.argsort(-V[m][:,2])][:40].round(1))
