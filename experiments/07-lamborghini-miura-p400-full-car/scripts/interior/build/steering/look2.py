from itk import *
for n in ['steeringColumn_a.blkplastic_lgl','steeringColumn_a.carpet_001','steeringColumn_a.metalpainted_001','pedalBrake_a.metalpainted_001','pedalBrake_a.metalpainted_alpha','pedalClutch_a.metalpainted_001','pedalClutch_a.metalpainted_alpha','pedalGas_a.metalpainted_001','pedalGas_a.metalpainted_alpha','pedals_a.blkplastic_ridges_001','pedals_a.metalpainted_001','pedals_a.metalpainted_alpha']:
    m=load(n);print('##',n,m.bounds.round(1).tolist());describe(m)
