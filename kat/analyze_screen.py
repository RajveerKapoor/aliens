"""Preliminary screen, retains every input row and overlapping reason flags."""
from pathlib import Path
import numpy as np,pandas as pd,json,sys
from dynamics import rv_mass_function,astrometric_function,companion_mass
from tap import log
published=pd.read_csv('data/bh_two_body_orbit_all.csv',dtype={'source_id':'string'})
for path in ([Path(p) for p in sys.argv[1:]] if len(sys.argv)>1 else Path('raw').glob('*screen.csv')):
 d=pd.read_csv(path,dtype={'source_id':'string','solution_id':'string','flags':'Int64'})
 if 'period' not in d:continue
 d['f_rv']=rv_mass_function(d.period,d.semi_amplitude_primary,d.eccentricity)
 d['F_photocentre']=astrometric_function(d.period,d.semi_major_axis,d.parallax)
 d['published_bh_table']=d.source_id.isin(published.source_id)
 d['parallax_snr']=d.parallax/d.parallax_error
 d['period_fractional_error']=d.period_error/d.period
 d['rv_k_snr']=d.semi_amplitude_primary/d.semi_amplitude_primary_error
 d['a0_snr']=d.semi_major_axis/d.semi_major_axis_error
 d['obvious_SB2']=d.solution_type.str.contains('SB2') | d.semi_amplitude_secondary.notna()
 d['pulsation_model']=d.solution_type.str.contains('Pulsation')
 d['VIMO_model']=d.solution_type.eq('VIMO')
 d['large_gof']=d.gof.abs()>5
 d['low_parallax_snr']=d.parallax.notna() & (d.parallax_snr<10)
 d['poorly_constrained_model']=d.solution_type.eq('OrbitalPoorlyConstrained')
 d['scanangle_model']=d.solution_type.str.contains('ScanAngle')
 # Flags overlap; no blanket alias rejection. 25-63d is a caution interval only.
 d['period_in_25_63d']=d.period.between(25,63)
 d['near_annual_2pct']=abs(d.period/365.25-1)<.02
 d['high_dynamic_signal']=(d.f_rv>=.1)|(d.F_photocentre>=.1)
 for m1 in [.6,1.,1.5,3.,10.]:
  for fcol,tag in [('f_rv','rv_min'),('F_photocentre','dark_ast')]:
   sel=d.high_dynamic_signal & (d[fcol]>0)
   col=tag+'_M1_'+str(m1)
   d[col]=np.nan
   d.loc[sel,col]=[companion_mass(f,m1) for f in d.loc[sel,fcol]]
 # No primary mass known yet. Scenario grid is sensitivity analysis, NOT estimates.
 cleanish=d.high_dynamic_signal & ~d.obvious_SB2 & ~d.pulsation_model & ~d.VIMO_model & ~d.large_gof & ~d.low_parallax_snr & ~d.poorly_constrained_model
 top=d[cleanish].copy(); top['priority']=top[['f_rv','F_photocentre']].max(axis=1);top=top.sort_values('priority',ascending=False)
 out=Path('results')/path.stem
 d.to_parquet(str(out)+'_ledger.parquet',index=False)
 top.to_csv(str(out)+'_shortlist.csv',index=False)
 counts={k:int(d[k].sum()) for k in ['published_bh_table','obvious_SB2','pulsation_model','VIMO_model','large_gof','low_parallax_snr','poorly_constrained_model','scanangle_model','period_in_25_63d','near_annual_2pct','high_dynamic_signal']}
 counts.update(input_rows=len(d),preliminary_quality_kept=len(top),novelty_unchecked=int((~top.published_bh_table).sum()),incomplete_maxrec_suspected=(len(d)>=1000000))
 Path(str(out)+'_counts.json').write_text(json.dumps(counts,indent=2));log('PRELIMINARY INCOMPLETE SCREEN '+path.name+' counts '+json.dumps(counts)+' Reasons overlap. All rows retained with flags, not astrophysical exclusions. Scenario M1 grid not primary estimates. No clean candidate established.');print(counts,flush=True);print(top[['source_id','solution_type','period','f_rv','F_photocentre','gof','published_bh_table']].head(20).to_string(index=False),flush=True)
