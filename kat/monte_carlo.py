"""Local Gaussian covariance propagation, not a posterior orbit re-fit.

Bounds discarded rather than wrapped or silently clipped. Catalogue-primary-mass
uncertainty may correlate with astrometry and is not a full binary SED posterior.
"""
import numpy as np
from covariance import decode
from dynamics import rv_mass_function,astrometric_function,companion_mass
from consistency import dark_consistency
Q=[0.00135,0.16,0.5,0.84,0.99865]
def propagate(row,m1=None,m1_lower=None,m1_upper=None,n=5000,seed=20261202):
 names,cov=decode(row)
 needed=[x for x in ['period','eccentricity','semi_amplitude_primary','semi_major_axis','parallax','inclination'] if x in names]
 idx=[names.index(x) for x in needed]
 rng=np.random.default_rng(seed)
 delta=rng.multivariate_normal(np.zeros(len(idx)),cov[np.ix_(idx,idx)],size=n,check_valid='raise')
 values={}
 for x in ['period','eccentricity','semi_amplitude_primary','semi_major_axis','parallax','inclination']:
  values[x]=np.full(n,float(row.get(x,np.nan)))
 for j,x in enumerate(needed):values[x]+=delta[:,j]
 P,e,K,a,px,inc=(values[x] for x in ['period','eccentricity','semi_amplitude_primary','semi_major_axis','parallax','inclination'])
 physical=(P>0)&(e>=0)&(e<1)
 rv=physical&np.isfinite(K)&(K>0)
 # Source bias is an approximate calibrated correction; its systematics are NOT included here.
 bias=float(row.get('s_tentative_parallax_bias',np.nan));pxc=px-bias
 ast=physical&np.isfinite(a)&(a>0)&np.isfinite(pxc)&(pxc>0)
 f=rv_mass_function(P,K,e);F=astrometric_function(P,a,pxc)
 f[~rv]=np.nan;F[~ast]=np.nan
 report={'draws':n,'rv_valid_draws':int(rv.sum()),'ast_valid_draws':int(ast.sum()),'mass_error_model':'native orbit Gaussian; approximate independent split-normal M1; fixed catalogue parallax bias, no systematic error model','covariance_parameters':needed}
 def summarize(tag,x):
  finite=np.isfinite(x)
  if finite.any():
   report[tag+'_quantiles']=np.quantile(x[finite],Q).tolist();report[tag+'_fraction_gt3']=float(np.mean(x[finite]>3));report[tag+'_fraction_gt2p5']=float(np.mean(x[finite]>2.5))
 summarize('f_rv',f);summarize('F_ast_dark_conditional',F)
 if m1 is not None and np.isfinite(m1) and m1>0:
  z=rng.normal(size=n);lo=float(m1_lower) if m1_lower is not None else float('nan');hi=float(m1_upper) if m1_upper is not None else float('nan')
  if np.isfinite(lo) and np.isfinite(hi) and 0<lo<=m1<=hi:
   M1=m1+z*np.where(z<0,m1-lo,hi-m1);report['M1_uncertainty_used']=True
  else:M1=np.full(n,m1);report['M1_uncertainty_used']=False
  for tag,fun in [('M2min_rv',f),('M2_dark_ast_conditional',F)]:
   masses=np.array([companion_mass(ff,mm) if np.isfinite(ff) and ff>0 and mm>0 else np.nan for ff,mm in zip(fun,M1)])
   summarize(tag,masses)
 both=rv&ast&np.isfinite(inc)
 ratio,beta=dark_consistency(f,F,inc);ratio[~both]=np.nan;beta[~both]=np.nan
 if both.any():
  report['dark_consistency_ratio_quantiles']=np.nanquantile(ratio,Q).tolist();report['near_primary_beta_over_B_quantiles']=np.nanquantile(beta,Q).tolist()
 return report
if __name__=='__main__':
 row={'solution_type':'SB1','bit_index':127,'correlations':[0.]*15,'period':100.,'eccentricity':0.,'semi_amplitude_primary':60.,'parallax':1.,'inclination':90.,'semi_major_axis':float('nan'),'s_tentative_parallax_bias':-.05}
 for x in ['center_of_mass_velocity','period','semi_amplitude_primary','eccentricity','arg_periastron','t_periastron']:row[x+'_error']=.01
 # Circular fixed e and omega, physical sampling keeps exactly circular e.
 row['bit_index']=121
 out=propagate(row,1.,.9,1.1,n=500);assert out['rv_valid_draws']==500;assert 'M2min_rv_quantiles' in out;assert 'F_ast_dark_conditional_quantiles' not in out
 print('Monte Carlo native-covariance circular-orbit self-test passed')
