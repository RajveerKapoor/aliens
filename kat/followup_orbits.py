"""Fetch full solution/covariance only for high-dynamics prioritization rows; no epoch data."""
from tap import query,log
from pathlib import Path
import pandas as pd
extra=['tentative_parallax_bias','astrometry_origin','astrometric_params','winning_source_id_astro','unreliable_astrometry','ap_origin','extinction_origin','radial_velocity_origin','rv_nb_transits','phot_g_mean_mag','bp_rp','teff','logg','ag','ebpminrp','parallax','parallax_error','ruwe']
d=pd.read_csv('results/preliminary_followup.csv',dtype={'source_id':'string'})
ids=d.loc[(d.f_rv>=1)|(d.F_photocentre>=1),'source_id'].drop_duplicates().tolist()
for i in range(0,len(ids),100):
 label=f'orbit_followup_main_{i//100:03d}'
 if (Path('raw')/(label+'.csv')).exists():continue
 q='SELECT n.*,'+','.join('s.'+s+' AS s_'+s for s in extra)+' FROM gaiadr4.nss_two_body_orbit AS n LEFT OUTER JOIN gaiadr4.gaia_source AS s ON n.source_id=s.source_id WHERE n.source_id IN ('+','.join(ids[i:i+100])+')'
 text=query(label,q,maxrec=10000); print(label,len(text),flush=True)
parts=[pd.read_csv(p,dtype={'source_id':'string','solution_id':'string','flags':'Int64','bit_index':'Int64','s_winning_source_id_astro':'string'}) for p in sorted(Path('raw').glob('orbit_followup_main_*.csv'))]
a=pd.concat(parts,ignore_index=True);a.to_csv('results/orbit_followup_main.csv',index=False)
log('Full-parameter orbit follow-up high initial partial subset '+str(len(ids))+' requested sources, '+str(len(a))+' solutionrows '+str(a.source_id.nunique())+' distinct sources. Native covariance and parallax bias now retrievable; no epoch data. Initial input incomplete, does not define final candidate sample.')
