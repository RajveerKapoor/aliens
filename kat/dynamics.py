"""Binary dynamics in solar units. No discovery claims from synthetic checks."""
import numpy as np
from scipy.optimize import brentq
from astropy.constants import G,M_sun
from astropy import units as u
RV_FACTOR=(u.day*(u.km/u.s)**3/(2*np.pi*G*M_sun)).decompose().value

def rv_mass_function(period_d,k_kms,e):
 p,k,e=np.broadcast_arrays(period_d,k_kms,e)
 with np.errstate(invalid='ignore'):
  f=RV_FACTOR*p*k**3*(1-e**2)**1.5
 return np.where((p>0)&(k>0)&(e>=0)&(e<1),f,np.nan)

def astrometric_function(period_d,a0_mas,parallax_mas):
 p,a,px=np.broadcast_arrays(period_d,a0_mas,parallax_mas)
 with np.errstate(invalid='ignore',divide='ignore'):
  f=(a/px)**3/(p/365.25)**2
 return np.where((p>0)&(a>0)&(px>0),f,np.nan)

def companion_mass(f,m1,sini=1.):
 """RV minimum for sini=1, or astrometric dark-companion mass, NOT both."""
 if not(np.isfinite(f) and np.isfinite(m1) and np.isfinite(sini)) or f<=0 or m1<0 or sini<=0 or sini>1:return np.nan
 q=f/sini**3
 lo=q
 hi=max(q+2*m1+1.,1.)
 while hi**3/(m1+hi)**2<q:hi*=2
 return brentq(lambda m:m**3/(m1+m)**2-q,lo,hi)

def photocentre_function(m1,m2,beta):
 return (m1+m2)*abs(m2/(m1+m2)-beta)**3

def assert_selftests():
 # Inject and recover examples are UNIT TESTS, not astronomical sources.
 for m1,m2 in [(1,3),(.8,33),(10,2.5),(.6,1.4)]:
  f=m2**3/(m1+m2)**2
  assert np.isclose(companion_mass(f,m1),m2)
  assert np.isclose(photocentre_function(m1,m2,0),f)
  p=400.;a=(f*(p/365.25)**2)**(1/3)*2.
  assert np.isclose(astrometric_function(p,a,2.),f)
  k=(f/(RV_FACTOR*p))**(1/3)
  assert np.isclose(rv_mass_function(p,k,0),f)
 assert np.isnan(companion_mass(-1,1))
 assert np.isnan(rv_mass_function(10,20,1.2))
 assert np.isnan(astrometric_function(100,1,-1))
 assert photocentre_function(1,1,.5)==0
if __name__=='__main__':
 assert_selftests();print('Self-tests passed. RV factor',RV_FACTOR)
