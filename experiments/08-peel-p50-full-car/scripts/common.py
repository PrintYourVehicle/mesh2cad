import os,pickle,numpy as np,trimesh
os.environ.setdefault('VTK_DEFAULT_OPENGL_WINDOW','vtkOSOpenGLRenderWindow')
W=os.environ.get('P50_WORK','work')
OUT=os.environ.get('P50_OUT','out')
S=896.6; Z0=43.6     # mm per game unit (length over bumpers 1370 mm); ground plane at z=0
_D=None
def raw(name='full'):
    global _D
    if _D is None:_D={}
    if name not in _D:_D[name]=pickle.load(open(f'{W}/{name}.pkl','rb'))
    return _D[name]
def obj(*names,src='full',weld=True):
    D=raw(src);V=[];T=[];n=0
    for k in names:
        v,t=D[k];V.append(v*S+[0,0,Z0]);T.append(t+n);n+=len(v)
    m=trimesh.Trimesh(np.vstack(V),np.vstack(T),process=False)
    if weld:m.merge_vertices(merge_tex=True,merge_norm=True,digits_vertex=2)
    return m
BODY=['body_a_LODS0 carPaint','body_a_LODS0 carPaint_004','doorLF_a_LODS0 carPaint|doorlf_a']
