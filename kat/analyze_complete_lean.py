"""All-table lean coverage and analytic mass thresholds, no epoch input."""
from pathlib import Path
import pandas as pd,numpy as np,json,hashlib
from dynamics import rv_mass_function,astrometric_function
from tap import log
published=set(pd.read_csv('data/bh_two_body_orbit_all.csv',dtype={'source_id':'string'}).source_id)
counts={};high=[];parts=[];total=0;typecounts={}
for i in range(7):
 label=f'nss_two_body_orbit_lean_{i}';p=Path('raw/'+label+'.csv');j=json.loads(Path('raw/'+label+'.json').read_text())
 if j.get('status')!=200 or hashlib.sha256(p.read_bytes()).hexdigest()!=j['sha256']:raise RuntimeError('unverified '+label)
 part=0
 for d in pd.read_csv(p,dtype={'source_id':'string','solution_id':'string'},chunksize=100000):
  part+=len(d);total+=len(d)
  d['f_rv']=rv_mass_function(d.period,d.semi_amplitude_primary,d.eccentricity)
  d['F_raw_dark_conditional']=astrometric_function(d.period,d.semi_major_axis,d.parallax)
  d['published_DR4_BH_table']=d.source_id.isin(published)
  d['priority']=d[['f_rv','F_raw_dark_conditional']].max(axis=1)
  for typ,num in d.solution_type.value_counts().items():typecounts[typ]=typecounts.get(typ,0)+int(num)
  for cutoff in [.001,.01,.05,.1,.2,.5,1,2,3,10]:counts[str(cutoff)]=counts.get(str(cutoff),0)+int((d.priority>=cutoff).sum())
  high.append(d[d.priority>=.1])
  d.to_parquet(f'results/lean_main_{i}_{part}.parquet',index=False)
 if part>=2000000:raise RuntimeError('MAXREC unproven '+label)
 parts.append(part)
expected=int(pd.read_csv('raw/nss_two_body_orbit_counts.csv')['n'].sum())
report={'main_rows':total,'expected':expected,'count_matches':total==expected,'partitions':parts,'solution_types':typecounts,'overlapping_nominal_function_counts_not_candidate_counts':counts,'bias_correction_applied':False,'primary_masses_assumed':False,'supplementary_covered':False}
Path('results/lean_main_coverage.json').write_text(json.dumps(report,indent=2))
d=pd.concat(high,ignore_index=True);d.to_parquet('results/lean_main_high_point1.parquet',index=False);d.sort_values('priority',ascending=False).head(20000).to_csv('results/lean_main_top20000.csv',index=False)
log('COMPLETE MAIN LEAN ANALYSIS '+json.dumps(report)+' All mainrows retainedpartitionedParquet. Supplementnotyetincluded. RawphotocentreF isNOTabsolute companionminimum; noquality,noprimarymass,nobiascutapplied. Nonearestpaperhit doesnotnoveltyestablish.');print(json.dumps(report,indent=2),flush=True)
if total!=expected:raise RuntimeError('Counts mismatch')
