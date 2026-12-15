import sys, time
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Check
sh = TopoDS_Shape(); BRepTools.Read_s(sh, sys.argv[1], BRep_Builder())
t0 = time.time(); chk = BRepAlgoAPI_Check(sh, True, True)   # geometry + self-interference
print('BOP check valid', chk.IsValid(), '%.0fs' % (time.time() - t0))
res = chk.Result()
from collections import Counter
c = Counter()
for r in res: c[str(r.GetCheckStatus())] += 1
print(dict(c))
