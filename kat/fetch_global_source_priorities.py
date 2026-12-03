"""Global source astrophysics for nominal f/F>=1, no quality/type veto.
Not complete below1; full primary-mass screen must add such objects later.
"""
from pathlib import Path
import pandas as pd,json
from tap import query,log
from fetch_complete_full import cache_valid
x=pd.read_parquet('results/lean_main_high_point1.parquet');ids=x.loc[x.priority.ge(1),'source_id'].drop_duplicates().tolist()
Path('results/global_source_priority_ids.json').write_text(json.dumps(ids));log('Global independent full-sky f/F>=1sourceprefetch '+str(len(ids))+' uniqueIDs; not a BHcut, notcompletebelow1. Allsolutiontypesretained.')
for start in range(0,len(ids),250):
 label=f'global_source_high1_{start//250:03d}'
 if cache_valid(label):continue
 q='SELECT * FROM gaiadr4.gaia_source WHERE source_id IN ('+','.join(ids[start:start+250])+')'
 try:query(label,q,maxrec=10000)
 except Exception as e:log('Global source partition failed '+label+' '+repr(e));continue
print('global source high1 queries attempted; individualstatus+IDcoverage mustvalidate',flush=True)
