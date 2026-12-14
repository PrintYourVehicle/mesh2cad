import trimesh,numpy as np,sys
m=trimesh.load(sys.argv[1])
print('triangles',len(m.faces),'watertight',m.is_watertight,'winding consistent',m.is_winding_consistent,'volume %.0f mm3'%m.volume,'euler',m.euler_number,'bodies',len(m.split(only_watertight=False)))
print('bbox',m.bounds.round(2).tolist())
print('mass at PLA 1.24 g/cm3: %.2f kg'%(m.volume*1.24e-3/1000))
