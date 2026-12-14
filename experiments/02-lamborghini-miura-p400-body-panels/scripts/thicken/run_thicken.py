import sys, time, os, thicken_core as tc
tc.DECIMATE = float(os.environ.get('DEC', '0'))
if os.environ.get('VLIMIT'): tc.QUALITY_LIMIT['standard'] = float(os.environ['VLIMIT'])
for key in sys.argv[2:]:
    info = tc.load_surface(f'in_{key}.stl'); t = time.time()
    res = tc.thicken(info, thickness=3.0, mode='back', quality=sys.argv[1])
    tc.save_stl(res.mesh, f'solid_{key}.stl')
    print(f'== {key}: {time.time()-t:.0f}s', ' | '.join(res.log), '| WARN:', res.warnings, flush=True)
