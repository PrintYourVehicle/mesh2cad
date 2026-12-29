#!/usr/bin/env python3
"""Open STEP files in SolidCraft without its window and list what it finds: faces it left out, gaps, and unwanted kinks between faces.

usage: solidcraft_check.py panel.step [...] [--cli solidcraft-cli] [--dir reports]

Get solidcraft-cli from the SolidCraft 0.70+ download (inside the AppImage: usr/bin/solidcraft-cli, after `--appimage-extract`).
Kinks of 0.1-5 degrees are the ones that break zebra stripes; 5-30 can be a soft character line; above 30 is a real corner.
Limits of the program: at most 4,096 edges per body and 64 bodies per file. OpenCASCADE's own validity check passes faces that SolidCraft leaves out, so run both."""
import argparse, json, os, re, subprocess, sys, tempfile
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('files', nargs='+'); ap.add_argument('--cli', default=os.environ.get('SOLIDCRAFT_CLI', 'solidcraft-cli')); ap.add_argument('--dir', default=os.path.join(__import__('tempfile').gettempdir(), 'solidcraft_check'), help='where the raw reports go'); ap.add_argument('--timeout', type=int, default=900); a = ap.parse_args()
os.makedirs(a.dir, exist_ok=True); job = os.path.join(tempfile.mkdtemp(), 'continuity.json'); json.dump([dict(command='inspect.continuity', params=dict(samples=9))], open(job, 'w')); bad = 0
for f in a.files:
    out = os.path.join(a.dir, os.path.splitext(os.path.basename(f))[0] + '.json')
    if os.path.exists(out): os.remove(out)
    p = subprocess.run([a.cli, 'run', job, '--in', f, '--results', '--json-out', out], capture_output=True, text=True, timeout=a.timeout); log = p.stdout + p.stderr
    warn = [l.strip() for l in log.splitlines() if 'warn' in l.lower()]; left = [l for l in warn if re.search(r'left out|skipp|dropp|omitt|not import|reject', l, re.I)]
    d = json.load(open(out)) if os.path.exists(out) else {}
    if isinstance(d, dict): print(f, 'FAILED:', d.get('error', {}).get('error', log[-300:]) if d else log[-300:]); bad = 1; continue
    E = [(e['normal_angle_deg']['value'], e['length_mm'], e['normal_angle_deg']['at'], e['gap_mm']['value']) for b in d[0]['bodies'] for e in b['edges'] if 'normal_angle_deg' in e]
    band = lambda lo, hi: '%d edges, %.0f mm' % (sum(lo <= e[0] < hi for e in E), sum(e[1] for e in E if lo <= e[0] < hi))
    print(f"{f}: {len(d[0]['bodies'])} bodies, {len(E)} shared edges, largest gap {max([e[3] for e in E] or [0]):.3f} mm\n   smooth (<0.1°): {band(0, .1)}\n   KINK (0.1-5°):  {band(.1, 5)}\n   5-30°:          {band(5, 30)}\n   corner (>30°):  {band(30, 181)}")
    for e in sorted((e for e in E if .1 <= e[0] < 5), key=lambda e: -e[1])[:5]: print('      longest kinks: %.2f° over %.0f mm at %s' % (e[0], e[1], [round(x) for x in e[2]]))
    for l in left: print('   FACE LEFT OUT:', l[:300]); bad = 1
    if warn: print(f'   {len(warn)} import warnings, first:', warn[0][:240])
sys.exit(bad)
