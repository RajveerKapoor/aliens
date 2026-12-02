from tap import query,log
import pandas as pd,io
from pathlib import Path
scols=['ra','dec','phot_g_mean_mag','phot_bp_mean_mag','phot_rp_mean_mag','bp_rp','parallax','parallax_error','parallax_over_error','distance_gspphot','ruwe','astrometric_gof_al','astrometric_excess_noise','teff','logg','mh','ag','ebpminrp','blended','unreliable_astrometry','ipd_frac_multi_peak','ipd_gof_harmonic_amplitude','ipd_frac_high_gof','rv_assumed_sb2','fraction_double_lined','rv_nb_transits','rv_renormalised_gof','radial_velocity','radial_velocity_error','phot_variable_flag','phot_variable_best_class','phot_variable_score']
mcols=['m1','m1_lower','m1_upper','m2','m2_lower','m2_upper','fluxratio','fluxratio_lower','fluxratio_upper','combination_method','m1_ref','flag']
d=pd.read_csv('results/preliminary_followup.csv',dtype={'source_id':'string'})
d=d[(d.f_rv>=1)|(d.F_photocentre>=1)].copy()
ids=d.source_id.drop_duplicates().tolist()
for i in range(0,len(ids),100):
 label=f'enrich_high_{i//100:03d}'
 if (Path('raw')/(label+'.csv')).exists():continue
 q='SELECT s.source_id,'+','.join('s.'+s+' AS s_'+s for s in scols)+','+','.join('m.'+s+' AS m_'+s for s in mcols)+' FROM gaiadr4.gaia_source AS s LEFT OUTER JOIN gaiadr4.nss_masses AS m ON s.source_id=m.source_id WHERE s.source_id IN ('+','.join(ids[i:i+100])+')'
 text=query(label,q,maxrec=10000);print(label,len(text),flush=True)
parts=[pd.read_csv(p,dtype={'source_id':'string'}) for p in sorted(Path('raw').glob('enrich_high_*.csv'))]
a=pd.concat(parts,ignore_index=True)
a.to_csv('results/enriched_high_sources.csv',index=False)
log('Enrichment requested '+str(len(ids))+' distinct source IDs, returned '+str(len(a))+' rows; possible mass-table multiplicity must be checked. No absence interpreted as rejection.')
