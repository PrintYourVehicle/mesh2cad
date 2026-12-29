from pad import *
for p in((615,-380),(633,-338),(585,-362),(660,-295),(571,-430)):print(p,tn(p),ramp(p),floor_(p))
def gm(f,x0,x1,y0,y1,st=2):
    x=np.arange(x0,x1,st);y=np.arange(y0,y1,st);X=np.array([(a,b) for a in x for b in y],float);z=f(X);n=len(y);q=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(x)-1) for j in range(n-1)];q=np.array(q);return np.c_[X,z],np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]])
b=gm(lambda X:np.maximum(bulge(X),base(X)),104,250,-615,-460);t=gm(base,560,722,-450,-245);V_,F_=t;l,n=tn(V_[:,:2]);ok=(n>3)&(dlip(V_[:,:2])>3)&((V_[:,1]<-360)|(V_[:,0]>LIP[np.argmin(abs(LIP[:,1][:,None]-V_[:,1]),0),0]));t=(V_,F_[ok[F_].all(1)])
r=[ras.render([(*b,(.7,.7,.7))],(0,0,1),(660,480),crop=((190,-530,595),200),mode='zebra'),ras.render([(*b,(.7,.7,.7))],(-.3,.8,.8),(660,480),crop=((190,-530,595),200),mode='zebra'),ras.render([(*t,(.7,.7,.7))],(-.2,.6,.8),(660,480),crop=((560,-430,590),200),mode='zebra'),ras.render([(*t,(.7,.7,.7))],(-.3,.7,.6),(660,480),crop=((690,-290,600),160),mode='zebra')]
ras.tile([r]).save('an.png')
