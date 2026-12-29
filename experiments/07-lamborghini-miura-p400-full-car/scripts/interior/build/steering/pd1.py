from itk import *
np.set_printoptions(precision=1,suppress=True,linewidth=100)
def sh(n,k):
    V=load(n,pieces=[k]).vertices;print(n,k);print(np.array2string(V[np.lexsort((V[:,0],V[:,2].round(0)))]).replace('\n','') )
sh('pedalClutch_a.metalpainted_001',0);sh('pedalClutch_a.metalpainted_001',2);sh('pedalClutch_a.metalpainted_001',1);sh('pedalClutch_a.metalpainted_001',3)
sh('pedalGas_a.metalpainted_001',0);sh('pedalGas_a.metalpainted_001',1)
sh('pedalGas_a.metalpainted_alpha',0);sh('pedalGas_a.metalpainted_alpha',1)
sh('pedals_a.metalpainted_001',0);sh('pedals_a.metalpainted_001',2);sh('pedals_a.metalpainted_001',3);sh('pedals_a.metalpainted_001',4);sh('pedals_a.metalpainted_001',7)
sh('pedals_a.metalpainted_alpha',0);sh('pedals_a.metalpainted_alpha',1)
