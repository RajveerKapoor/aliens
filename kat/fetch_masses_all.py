"""Primary-mass estimates for full unfiltered orbit coverage, no epoch tables."""
from pathlib import Path
import pandas as pd,json
from tap import query,log
from fetch_complete_full import cache_valid
counts=query('nss_masses_complete_count','SELECT COUNT(*) AS n FROM gaiadr4.nss_masses',maxrec=100)
expected=int(pd.read_csv('raw/nss_masses_complete_count.csv')['n'].iloc[0]);total=0
for i in range(7):
 label=f'nss_masses_full_{i}';lo=i*10**18;hi=(i+1)*10**18
 if not cache_valid(label):query(label,f'SELECT source_id,m1,m1_lower,m1_upper,m1_ref,combination_method,flag,fluxratio,fluxratio_lower,fluxratio_upper FROM gaiadr4.nss_masses WHERE source_id>={lo} AND source_id<{hi}',maxrec=2000000)
 n=sum(len(d) for d in pd.read_csv('raw/'+label+'.csv',dtype={'source_id':'string','flag':'string'},chunksize=100000));total+=n
 if n>=2000000:raise RuntimeError('Mass table cap '+label)
 log(f'Complete primary mass catalogue partition {label} {n}rows; modelassumptions retained.')
report={'expected':expected,'rows':total,'count_matches':total==expected}
Path('results/nss_masses_full_coverage.json').write_text(json.dumps(report,indent=2));log('Mass coverage '+json.dumps(report));print(report)
if total!=expected:raise RuntimeError('Mass coverage mismatch')
