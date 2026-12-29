"""print STLs for the release: left parts as made, right parts as exact mirrors. usage: mirror_print.py out_folder"""
import sys,os,trimesh
O=sys.argv[1];os.makedirs(O,exist_ok=True)
for n,l,r in(('tail_panel','tail_panel',None),('door_left','door_left','door_right'),('sill_left','sill_left','sill_right'),('cabin_L','cabin_left_half','cabin_right_half'),('front_clam_L','front_clam_left_half','front_clam_right_half'),('rear_clam_L','rear_clam_left_half','rear_clam_right_half')):
    m=trimesh.load(f'out/print/{n}_3mm.stl',process=False);m.export(f'{O}/miura_p400_exp07_{l}_3mm.stl')
    if r: m.vertices=m.vertices*[-1,1,1];m.faces=m.faces[:,::-1];v=m.volume;m.export(f'{O}/miura_p400_exp07_{r}_3mm.stl');print(r,'volume cm3',round(v/1000,1))
