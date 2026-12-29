from src import *
def valleys(x):
    p=chain(section(P,(CX+x,0,0),(1,0,0)));p=p if p[0,2]<300 else p[::-1]
    d=np.linalg.norm(np.diff(p,axis=0),axis=1);r=[]
    for i in range(1,len(p)-1):
        if d[i-1]<7 and d[i]<7:
            a,b=p[i-1],p[i+1];h=np.linalg.norm(np.cross(b-a,p[i]-a))/(np.linalg.norm(b-a)+1e-9)
            v1=unit(p[i]-a);v2=unit(b-p[i]);c=v1@v2
            if c<.6:r.append((i,h,p[i]))
    o=[]
    for q in r:
        if o and np.linalg.norm(o[-1][2]-q[2])<12:o[-1]=max(o[-1],q,key=lambda t:t[1])
        else:o.append(q)
    return p,o
if __name__=='__main__':
    for x in(-115,-60,3,60,115):
        p,r=valleys(x);print(x,len(p),len(r),[(tuple(q[1:].round().astype(int)),round(h,1)) for i,h,q in r])
