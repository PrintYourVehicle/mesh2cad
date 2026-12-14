import numpy as np
def load(path):
    V=[];F=[]
    for l in open(path):
        if l.startswith('v '): V.append([float(t) for t in l.split()[1:4]])
        elif l.startswith('f '):
            F.append([int(t.split('/')[0])-1 for t in l.split()[1:]])
    return np.array(V),F
if __name__=='__main__':
    V,F=load('POR_911GT3_hood.obj')
    print(V.min(0),V.max(0),V.max(0)-V.min(0))
    import collections; print(collections.Counter(len(f) for f in F))
