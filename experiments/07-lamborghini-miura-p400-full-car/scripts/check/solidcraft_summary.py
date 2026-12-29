import json,sys
for n in sys.argv[1:]:
    d=json.load(open(f'out/{n}.json'));e=[x for b in d[0]['bodies'] for x in b['edges'] if 'normal_angle_deg' in x]
    a=sorted((x['normal_angle_deg']['value'],round(x['length_mm']),[round(c) for c in x['normal_angle_deg']['at']]) for x in e)
    L=sum(x[1] for x in a) or 1;f=lambda lo,hi:(sum(lo<=x[0]<hi for x in a),round(sum(x[1] for x in a if lo<=x[0]<hi)))
    g=max(x['gap_mm']['value'] for x in e);print(n,'edges',len(a),'<.1',f(0,.1),'.1-1',f(.1,1),'1-5',f(1,5),'5-30',f(5,30),'>30',f(30,181),'maxgap %.3f'%g, 'worst smooth',[x for x in a if .5<x[0]<20][-4:])
