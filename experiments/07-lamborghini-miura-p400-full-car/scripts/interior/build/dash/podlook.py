from dk import *
for i in (0,1):
    m=load('gaugePod_a.blkleather_mgl',pieces=[i]);V=m.vertices;c0=V[:,0].mean();print('POD',i,m.bounds.round(1).tolist())
    # front lip: most rearward vertex per angle
    lo=[]
    cx,cz=(m.bounds[0]+m.bounds[1])[[0,2]]/2;a=np.arctan2(V[:,2]-554,V[:,0]-cx)
    f=[V[(abs((a-t+np.pi)%(2*np.pi)-np.pi)<.2)] for t in np.arange(0,2*np.pi,.26)];f=np.array([q[q[:,1].argmax()] for q in f if len(q)])
    q=fit_circle(f);print('front circle',[np.round(x,3) for x in q])
    n=q[1]*np.sign(q[1][1]);print('normal',n.round(3))
    for y in (-315,-325,-340,-360,-380,-400,-420,-440,-460,-480,-500,-520,-540,-560,-580):
        s=sec(m,(0,y,0),(0,1,0))
        if not len(s):continue
        P=s.reshape(-1,3);R=np.hypot(P[:,0]-cx,P[:,2]-554);
        ou=P[R>72.5] if y>-352 else P
        if len(ou)<6:continue
        try:
            C=fit_circle(ou);print(y,len(ou),'c',C[0][[0,2]].round(2),'R',round(C[2],2),'err',round(C[3],2),'zmax',ou[:,2].max().round(1),'zmin',ou[:,2].min().round(1))
        except Exception as e:print(y,e)
    h=(V-q[0])@n;r=np.linalg.norm((V-q[0])-h[:,None]*n,axis=1);k=(h>-45);o=np.lexsort((r[k],h[k].round(0)));print(sorted(set(zip(h[k].round(0),r[k].round(0)))))
for n in ('gaugePod_a.blkplastic_lgl','gaugeCluster_a.gauge_001','glassGaugeCluster_a.gls_clear','speed_a.aluminum_machine','speed_a.blkplastic_lgl','speed_a.gauge_needle_002','tach_a.gauge_needle_002','tach_a.aluminum_machine'):
    m=load(n)
    for q in m.split(only_watertight=False):
        if q.area<30:continue
        V=q.vertices
        if len(V)<7:print(n,V.round(1).tolist());continue
        c=q.bounds.mean(0);r=np.hypot(V[:,0]-c[0],V[:,2]-c[2]);print(n,c.round(2),sorted(set(zip(V[:,1].round(1).tolist(),r.round(1).tolist())))[:60])
