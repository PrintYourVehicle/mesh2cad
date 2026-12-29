"""Shared geometry: game mesh, experiment 6 surface, experiment 7 surface and cage, body-line rows. Caches to ~/w/geo.npz-style files."""
import json,glob,os,sys,numpy as np,trimesh,pickle
R=os.path.expanduser('~/w/repo/mesh2cad/');E6=glob.glob(R+'experiments/06*')[0];E7=glob.glob(R+'experiments/07*')[0]
sys.path.insert(0,R+'skills/mesh-to-subd-nurbs/scripts')
PAN=os.path.expanduser('~/w/panels/')
B=['front_clam','cabin','rear_clam','tail_panel','door_left','door_right','sill_left','sill_right']
def limit(c,level=4):
    from fit_subd_cage import limit_operator,_cs
    T,Q,C,fo=limit_operator(len(c['P']),c['F'],c['crease'],c['corners'],level,_cs(c));return T@np.array(c['P'],float),np.array(Q),np.array(fo)
def build():
    o={}
    o['game']={os.path.basename(f)[11:-4]:(lambda m:(np.array(m.vertices),np.array(m.faces)))(trimesh.load(f,process=False,force='mesh')) for f in glob.glob(R+'assets/lamborghini-miura-p400/panels_clean/*.obj')}
    o['cage6']={};o['x6']={}
    for n in B:
        c=json.load(open(f'{E6}/output/{n}/miura_p400_{n}_SubD_cage.json'));o['cage6'][n]=c;o['x6'][n]=limit(c)
    o['x7']={n:dict(np.load(PAN+n+'.npz')) for n in B}
    s=json.load(open(E7+'/output/cages/master_skin.json'));o['skin']=s;o['skinX']=limit(s)
    pickle.dump(o,open(os.path.expanduser('~/w/geo.pkl'),'wb'));return o
def get():
    f=os.path.expanduser('~/w/geo.pkl');return pickle.load(open(f,'rb')) if os.path.exists(f) else build()
if __name__=='__main__':
    o=build()
    for k in('game','x6'): print(k,{n:(len(v[0]),len(v[1])) for n,v in o[k].items()})
    print('07 faces',{n:len(np.unique(v['K'])) for n,v in o['x7'].items()});print('skin',len(o['skinX'][0]))
    for n,c in o['cage6'].items(): print(n,len(c['F']),len(c['crease']),sorted(set(c['crease_s'])))
