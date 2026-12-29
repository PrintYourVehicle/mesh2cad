import json,bpy,collections
c=json.load(open('/root/work/parts/steering/steering_wheel_hub/steering_wheel_hub.json'))
def chk(F):
    d=collections.Counter((a,b) for q in F for a,b in zip(q,list(q[1:])+[q[0]]));return [e for e,k in d.items() if k>1][:5]
print('json',chk(c['F']))
me=bpy.data.meshes.new('x');me.from_pydata(c['P'],[],c['F']);print('pre',chk([list(p.vertices) for p in me.polygons]));print('validate',me.validate(verbose=True));print('post',len(me.polygons),chk([list(p.vertices) for p in me.polygons]))
