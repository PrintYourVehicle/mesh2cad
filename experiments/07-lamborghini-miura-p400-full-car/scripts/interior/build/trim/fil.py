from v import *
from scipy.optimize import minimize
def bs(C,n=12):
    C=np.vstack([2*C[0]-C[1],C,2*C[-1]-C[-2]]);t=np.linspace(0,1,n)[:,None];o=[]
    for i in range(len(C)-3):
        a,b,c,d=C[i:i+4];o.append(((1-t)**3*a+(3*t**3-6*t**2+4)*b+(-3*t**3+3*t*t+3*t+1)*c+t**3*d)/6)
    return np.vstack(o)
def fitfil(C0,A,C1,arc):
    C0,A,C1,arc=[np.array(x,float) for x in(C0,A,C1,arc)];u=unit(C0-A);v=unit(C1-A)
    R=resample(arc,40)
    def ctl(x):return np.array([C0,A+u*x[0],A+u*x[1],A+v*x[2],A+v*x[3],C1])
    def f(x):
        B=bs(ctl(x));D=np.linalg.norm(R[:,None]-B[None],axis=2).min(1);s=0
        for a,b in((x[0],x[1]),(x[3],x[2])):s+=max(0,4-(a-b))**2+max(0,1-b)**2
        return (D**2).mean()+s
    r=min((minimize(f,x0,method='Nelder-Mead',options=dict(maxiter=1500)) for x0 in([30,10,8,25],[20,5,5,20])),key=lambda r:r.fun);print(r.x.round(1),r.fun**.5);return r.x
if __name__=='__main__':
    fitfil((627.1,-611.1,108.2),(621.9,-511.,175.),(724.3,-506,175),[(623.5,-539.2,154.1),(626.5,-529.9,164.2),(631.8,-521.7,171.),(639.7,-514,174.9)])
    fitfil((629.,-617.3,368.3),(626.,-516.8,368.3),(732.8,-505.2,368.3),[(626.5,-537.8,368.3),(629.8,-528.3,368.3),(635.1,-521.6,368.3),(643.3,-516.3,368.3)])
    fitfil((581.9,441.9,90.4),(596.,370.,180.5),(693,373.7,180.5),[(593.2,381.1,162.7),(597,377.3,171.8),(601.8,375.3,176.6),(610.9,373.7,180.4)])
    fitfil((597.7,632.9,562.6),(597.8,597.,557.8),(678.7,599.6,560.9),[(597.9,609.3,552.1),(597.9,604.2,557.1),(604.2,599.5,561.4),(612,599.5,561.3)])
    print('free apex')
    def ff(C0,C1,arc,d0):
        C0,C1,arc=[np.array(x,float) for x in(C0,C1,arc)];u=unit(arc[0]-C0);v=unit(arc[-1]-C1);a0=np.linalg.norm(arc[0]-C0);a1=np.linalg.norm(arc[-1]-C1);R=np.vstack([resample(np.vstack([C0,arc]),200)[60:],resample(np.vstack([arc,C1]),200)[:120]])
        ctl=lambda x:np.array([C0,C0+u*(a0-x[0]),x[2:5],C1+v*(a1-x[1]),C1])
        def f(x):return ((np.linalg.norm(R[:,None]-bs(ctl(x),20)[None],axis=2).min(1))**2).mean()
        r=minimize(f,[10,10,*d0],method='Nelder-Mead',options=dict(maxiter=4000,maxfev=4000));print(r.fun**.5,np.linalg.norm(R[:,None]-bs(ctl(r.x),20)[None],axis=2).min(1).max(),ctl(r.x).round(1).tolist())
    ff((627.1,-611.1,108.2),(724.3,-506,175),[(623.5,-539.2,154.1),(626.5,-529.9,164.2),(631.8,-521.7,171.),(639.7,-514,174.9)],(622,-511,175))
    ff((629.,-617.3,368.3),(732.8,-505.2,368.3),[(626.5,-537.8,368.3),(629.8,-528.3,368.3),(635.1,-521.6,368.3),(643.3,-516.3,368.3)],(626,-517,368))
    ff((581.9,441.9,90.4),(693,373.7,180.5),[(593.2,381.1,162.7),(597,377.3,171.8),(601.8,375.3,176.6),(610.9,373.7,180.4)],(596,370,180))
