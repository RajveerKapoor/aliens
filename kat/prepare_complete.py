"""Fetch lean all-orbit input, partitioned by source ID to preserve rejection ledger."""
from tap import query,log
from pathlib import Path
import pandas as pd, io
cols='source_id,solution_id,solution_type,period,eccentricity,semi_amplitude_primary,semi_major_axis,parallax'
# 6 million orbit rows only, not epoch tables. Finite ADQL integer partitions avoid float source-ID loss.
for tab in ['nss_two_body_orbit','nss_two_body_orbit_supp']:
 count=query(tab+'_complete_count',f'SELECT COUNT(*) AS n FROM gaiadr4.{tab}')
 print(tab,count,flush=True)
 # main catalogue SOURCE_ID partitions, supplemental small enough unpartitioned.
 ranges=[(i*1000000000000000000,(i+1)*1000000000000000000) for i in range(7)] if not tab.endswith('_supp') else [(0,7000000000000000000)]
 for i,(lo,hi) in enumerate(ranges):
  label=f'{tab}_lean_{i}'
  if (Path('raw')/(label+'.csv')).exists():continue
  text=query(label,f'SELECT {cols} FROM gaiadr4.{tab} WHERE source_id>={lo} AND source_id<{hi}',maxrec=2000000)
  df=pd.read_csv(io.StringIO(text),dtype={'source_id':'string','solution_id':'string'})
  log(f'Parsed {label} {len(df)} rows. IDs preserved as strings. Completeness pending count comparison.'); print(label,len(df),flush=True)
