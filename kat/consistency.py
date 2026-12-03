"""Orbit consistency diagnostics, not final probabilistic selection."""
import numpy as np
FLAG_NAMES={0:'LARGE_GOF',1:'LARGE_ECCENTRICITY',2:'LARGE_ANGLE',8:'BAD_UNCHECKED_TRANSITS',9:'BAD_CHECKED_TRANSITS',10:'NO_SIGNIFICANT_PERIOD',11:'NO_SIGNIFICANT_PULSATION_PERIOD',12:'REFINED_NO_CONVERGENCE',13:'BAD_REFINED_COVARIANCE',14:'LUCY_TEST_APPLIED',15:'CIRCULAR_NO_CONVERGENCE',16:'BAD_CIRCULAR_COVARIANCE',17:'BAD_TREND_COVARIANCE',18:'PULSATION_NO_CONVERGENCE',19:'BAD_PULSATION_COVARIANCE',20:'CIRCULAR_PULSATION_NO_CONVERGENCE',21:'BAD_CIRCULAR_PULSATION_COVARIANCE',22:'OUTSIDE_E_LOGP_ENVELOPE',23:'MODEL_AND_RESIDUAL_TRENDS',24:'COMPOSITE_NO_CONVERGENCE',25:'BAD_COMPOSITE_COVARIANCE',26:'SOME_DOUBLE_LINED_TRANSITS',27:'SIGNIFICANT_SCAN_ANGLE',28:'BAD_SCAN_ANGLE_COVARIANCE',29:'SIGNIFICANT_SCAN_ANGLE_HARMONIC',30:'PERIOD_ALSO_IN_PHOTOMETRY',32:'NO_ECLIPSING_COVARIANCE',40:'INFINITE_VARIANCE_REPLACED',48:'COMBINED_SOLUTION_EXISTS',49:'COMBINATION_BAD_F2',50:'COMBINATION_DIFFERENT_COMPONENTS',51:'DUPLICATE_ALIAS_PERIOD',52:'STOCHASTIC_TO_ORBITAL',53:'ECLIPSING_SPECTRO_TRIED',54:'ASTRO_SPECTRO_TRIED',55:'COMBINATION_FAILED',56:'TREND_COMBINATION',57:'DU434_INPUT_USED',58:'SWAPPED_RV_USED',59:'TIMEOUT_OCCURRED'}
def decode_flags(flag):
 value=int(flag);return [name for bit,name in FLAG_NAMES.items() if value&(1<<bit)]
def dark_consistency(f_rv,F_ast,inclination_deg):
 """Under beta=0 expect ratio1. beta/B can have two branches; return near-primary branch only."""
 sin=np.abs(np.sin(np.deg2rad(inclination_deg)))
 with np.errstate(invalid='ignore',divide='ignore'):
  ratio=F_ast*sin**3/f_rv
  beta_over_B=1-np.cbrt(ratio)
 return ratio,beta_over_B
if __name__=='__main__':
 f=2.;inc=60.;F=f/np.sin(np.deg2rad(inc))**3
 ratio,beta=dark_consistency(f,F,inc)
 assert np.isclose(ratio,1) and np.isclose(beta,0)
 assert decode_flags(1<<26)==['SOME_DOUBLE_LINED_TRANSITS']
 assert decode_flags(1<<30)==['PERIOD_ALSO_IN_PHOTOMETRY']
 print('Consistency and64-bit flag tests passed')
