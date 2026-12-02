"""Complete orbit solution screen, no dynamic pre-cut, no epoch tables."""
from pathlib import Path
import pandas as pd,json,hashlib,csv
from tap import query,log
COLS='source_id,solution_id,solution_type,subtype,ra,dec,period,period_error,eccentricity,eccentricity_error,parallax,parallax_error,semi_major_axis,semi_major_axis_error,inclination,inclination_error,semi_amplitude_primary,semi_amplitude_primary_error,semi_amplitude_secondary,gof,significance,efficiency,flags,astrometric_n_good_obs_al,rv_n_good_obs_primary,largest_gap_in_phase,conf_spectro_period,bootstrap_probability,mass_function'
def cache_valid(label):
 p=Path('raw')/(label+'.csv');j=Path('raw')/(label+'.json')
 if not p.exists() or not j.exists():return False
 m=json.loads(j.read_text());return m.get('status')==200 and hashlib.sha256(p.read_bytes()).hexdigest()==m.get('sha256') and 'source_id' in next(csv.reader(p.open()))
def run():
 for table in ['nss_two_body_orbit','nss_two_body_orbit_supp']:
  total=0;counts=[]
  count=int(pd.read_csv('raw/'+table+'_counts.csv')['n'].sum())
  bounds=[(i*10**18,(i+1)*10**18) for i in range(7)] if not table.endswith('_supp') else [(0,7*10**18)]
  for i,(lo,hi) in enumerate(bounds):
   label=f'{table}_full_{i}'
   if not cache_valid(label):query(label,f'SELECT {COLS} FROM gaiadr4.{table} WHERE source_id>={lo} AND source_id<{hi}',maxrec=2000000)
   n=sum(len(chunk) for chunk in pd.read_csv('raw/'+label+'.csv',dtype={'source_id':'string','solution_id':'string','flags':'Int64'},chunksize=100000))
   if n>=2000000:raise RuntimeError('Potential silent MAXREC truncation '+label)
   counts.append(n);total+=n;log(f'FULL ORBIT PARTITION {label} {n} rows no epoch data.');print(label,n,flush=True)
  report={'table':table,'rows':total,'expected':count,'partitions':counts,'count_matches':total==count}
  Path('results/'+table+'_full_coverage.json').write_text(json.dumps(report,indent=2));log('Full orbit input coverage '+json.dumps(report))
  if total!=count:raise RuntimeError('Full orbit count mismatch '+table)
if __name__=='__main__':run()
