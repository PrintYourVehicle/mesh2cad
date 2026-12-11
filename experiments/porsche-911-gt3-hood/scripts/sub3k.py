import numpy as np
S=np.load('work/ref_half_samples.npy'); i=np.random.default_rng(0).choice(len(S),3000,replace=False)
np.savetxt(__import__('os').environ.get('SC_SANDBOX','export/')+'ref_half_samples_3k.xyz',S[i],fmt='%.5f')
