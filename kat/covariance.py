"""Decode DR4 model-dependent correlation packing, fail closed on mismatch."""
import json,numpy as np
ASTRO=['ra','dec','parallax','pmra','pmdec']
CAMPBELL=['semi_major_axis','arg_periastron','pos_ascending_node','inclination']
ORB=ASTRO+CAMPBELL+['eccentricity','period','t_periastron']
COMBINED=ASTRO+CAMPBELL+['semi_amplitude_primary','center_of_mass_velocity','eccentricity','period','t_periastron']
SB1=['center_of_mass_velocity','period','semi_amplitude_primary','eccentricity','arg_periastron','t_periastron']
ALTERNATIVE=ASTRO+['a_thiele_innes','b_thiele_innes','f_thiele_innes','g_thiele_innes','eccentricity','period','t_periastron']+CAMPBELL+['astrometric_jitter']

def parameter_order(kind):
 if kind in ['Orbital','OrbitalPoorlyConstrained']:return ORB
 if kind=='OrbitalAlternative':return ALTERNATIVE
 if kind=='AstroSpectroSB1':return COMBINED
 if kind in ['SB1','SB1ScanAngleK1','SB1ScanAngleK12']:
  return SB1+(['velocity_scan_angle_cosine1','velocity_scan_angle_sine1'] if 'ScanAngle' in kind else [])+(['velocity_scan_angle_cosine2','velocity_scan_angle_sine2'] if kind.endswith('K12') else [])
 raise ValueError('Unsupported covariance model, requires independent definition check '+kind)

def decode(row):
 names=parameter_order(row['solution_type']); n=len(names); bit=int(row['bit_index'])
 if bit.bit_length()!=n+1:raise ValueError('bit_index/model dimension mismatch')
 coeff=row['correlations']
 if isinstance(coeff,str):
  # ARI CSV renders PostgreSQL flat numeric arrays as {v1,v2,...}, not JSON.
  text=coeff.strip()
  if text.startswith('{') and text.endswith('}'):
   content=text[1:-1]
   if '{' in content or '}' in content:raise ValueError('nested array unsupported')
   coeff=[float(x) if x.strip().upper()!='NULL' else float('nan') for x in content.split(',')] if content else []
  else:coeff=json.loads(text)
 if len(coeff)!=n*(n-1)//2:raise ValueError('packed correlation dimension mismatch')
 matrix=np.eye(n);k=0
 for j in range(1,n):
  for i in range(j):matrix[i,j]=matrix[j,i]=coeff[k];k+=1
 fitted=np.array([bool(bit & (1<<(n-1-i))) for i in range(n)])
 idx=np.flatnonzero(fitted);corr=matrix[np.ix_(idx,idx)]
 if not np.isfinite(corr).all():raise ValueError('nonfinite fitted correlation')
 if np.max(np.abs(corr))>1+1e-6:raise ValueError('invalid correlation coefficient')
 if np.linalg.eigvalsh(corr).min() < -1e-6:raise ValueError('non-positive-semidefinite correlation; no silent repair')
 sigma=np.array([float(row.get(names[i]+'_error',np.nan)) for i in idx])
 if not np.isfinite(sigma).all() or (sigma<=0).any():raise ValueError('invalid fitted uncertainty')
 return [names[i] for i in idx],corr*np.outer(sigma,sigma)

def selftest():
 row={'solution_type':'SB1','bit_index':127,'correlations':[0.]*15}
 row.update({s+'_error':2 for s in SB1})
 names,cov=decode(row);assert names==SB1;assert np.allclose(cov,np.eye(6)*4)
 row['correlations']='{'+','.join(['0']*15)+'}';assert np.allclose(decode(row)[1],cov)
 row['bit_index']=121 # circular e and omega fixed, but period fitted
 row['correlations']=[float('nan')]*15
 n=6;k=0
 for j in range(1,n):
  for i in range(j):
   if i in [0,1,2,5] and j in [0,1,2,5]:row['correlations'][k]=0.
   k+=1
 names,cov=decode(row);assert names==['center_of_mass_velocity','period','semi_amplitude_primary','t_periastron'];assert cov.shape==(4,4)
if __name__=='__main__':selftest();print('covariance packing and circular-mask tests passed')
