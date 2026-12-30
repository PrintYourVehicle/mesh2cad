"""Re-open every printable file named in the manifest: watertight, one body, fits the bed, sits on z=0. Writes the manifest."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from slice_all import *
from concurrent.futures import ProcessPoolExecutor
def chk(r):
    m=trimesh.load(OUT+'/print/'+r['file']);m.merge_vertices(digits_vertex=5);e=m.extents;b=[];q=man(m)
    if not m.is_watertight:
        if abs(q.volume()/1e3-r['cm3'])>.02*r['cm3']+.2:b.append('open')
        else:b.append('touch')
    if e.max()>200:b.append('size')
    if abs(m.bounds[0][2])>.01:b.append('z')
    if q.status()!=M.Error.NoError:b.append(str(q.status()))
    return b
if __name__=='__main__':
    R=[]
    for n,f,c in LIST:
        d=json.load(open(f'{W}/slice/{n}.json'))
        for r in d['rows']:r['folder']=f;R.append(r)
    with ProcessPoolExecutor(2) as ex:B=list(ex.map(chk,R,chunksize=16))
    from collections import Counter
    print(len(R),'files',Counter(x for b in B for x in b));print([ (r['file'],b) for r,b in zip(R,B) if b][:40])
    dup=[k for k,v in Counter(r['file'] for r in R).items() if v>1];print('duplicate names',dup)
    for a in('1_parts','2_disp'):
        q=[r for r in R if r['file'].startswith(a)];print(a,len(q),'pieces',round(sum(r['cm3'] for r in q)/1e3,2),'litres','largest',max(max(r['x'],r['y'],r['z']) for r in q),'supports>20cm2:',sum(r['supports_cm2']>20 for r in q))
    # pins per piece in the body
    json.dump(R,open(W+'/manifest.json','w'))
