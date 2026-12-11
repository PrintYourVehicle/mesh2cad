"""Re-run the whole mesh -> NURBS pipeline (Python side).  Usage:  python work/run_pipeline.py
Inputs : POR_911GT3_hood.obj (reference mesh)          Outputs: export/*.stp, export/*.igs, log_img/*.png
Order  : analyse -> crease/boundary curves -> fits + curve network -> trimmed STEP half -> full STEP/IGES -> deviation
         -> 3 mm printable solid (inner offset face + rim walls) -> solid STEP/IGES + thickness map"""
import subprocess, sys
steps=[['work/analyse.py'],['work/analyse2.py'],['work/sections.py'],['work/fit_global.py'],['work/creases.py'],
       ['work/curves.py'],['work/build.py','work/cfg_final.json'],['work/assemble.py'],['work/export_full.py','export'],
       ['work/tess.py','work/cad_tess_py.stl','0.5'],
       ['work/devmap.py','work/cad_tess_py.stl','log_img/14_deviation_final_half.png','Final deviation map (half model)'],
       ['work/zoomdev.py'],['work/curv.py'],['work/plot_layout.py'],
       ['work/build_solid.py','3.0'],['work/export_solid.py','export'],['work/solid_diag.py']]
for s in steps:
    print('>>',' '.join(s)); r=subprocess.run([sys.executable]+s)
    if r.returncode: sys.exit(r.returncode)
