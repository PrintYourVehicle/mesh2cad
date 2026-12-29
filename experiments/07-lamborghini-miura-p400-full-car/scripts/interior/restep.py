import sys,os,glob,json,subprocess
from multiprocessing import Pool
def go(f):
    D=os.path.dirname(f);s=os.path.basename(f)[:-5]
    if not os.path.exists(f'{D}/{s}.step'):return
    b=f'brep/{s}.brep'
    if os.path.exists(b) and os.path.getmtime(b)>os.path.getmtime(f):return
    p=subprocess.run([sys.executable,'tk/cage_to_step.py',f,f'{D}/{s}.step',b],capture_output=True,text=True)
    try:r=json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:r='FAILED '+p.stderr[-300:]
    q=json.load(open(f'{D}/qa.json'));m=os.path.basename(D);k='surface' if s==m else 'solid_'+s[len(m)+1:].replace('_solid','');q[k]['step']=r;json.dump(q,open(f'{D}/qa.json','w'),indent=1)
    print(s,r if isinstance(r,str) or not r['valid'] or r['faces']!=r['quads'] or r['free_edges']!=r['open_cage_edges'] else 'ok',flush=True)
fs=[f for f in glob.glob('parts/*/*/*.json') if not f.endswith('qa.json')]
# per folder one worker, since surface and solid share a qa.json
by={}
for f in fs:by.setdefault(os.path.dirname(f),[]).append(f)
def d(l):[go(f) for f in l]
if __name__=='__main__':
    with Pool(4) as p:p.map(d,sorted(by.values(),key=lambda l:-sum(os.path.getsize(f) for f in l)),chunksize=1)
    print('DONE')
