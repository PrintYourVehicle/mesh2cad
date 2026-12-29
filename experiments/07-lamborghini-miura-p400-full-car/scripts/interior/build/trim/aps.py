from k import *
a=load('pillarTrim_a.blkleather_mgl',pieces=[3])
nP=unit((-.35,.62,.62))
# plane through a point on door-side edge and normals fanning
st=[((728,-400,553),(0,1,0)),((728,-320,557),(0,1,0)),((728,-262,560),(0,1,0)),((728,-236,567),(0,.97,.25)),((724.7,-214.6,584),(-.05,.85,.5)),((716,-177.5,625),(-.2,.72,.62)),((697.8,-123.4,676.5),nP),((669.7,-55.9,733),nP),((630.5,22.3,796.4),nP),((588.2,91.3,850.9),nP),((564.7,127.4,877.8),nP)]
if __name__=='__main__':
    for o,n in st:
        for p in sec(a,o,n):print(np.round(n,2).tolist(),len(p),p.round(1).tolist())
