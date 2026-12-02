"""Assessment of presently available followups; explicitly not full-catalogue final."""
from pathlib import Path
import pandas as pd,numpy as np,json
from dynamics import rv_mass_function,astrometric_function,companion_mass
from consistency import decode_flags
from monte_carlo import propagate
from tap import log
ofiles=[p for p in Path('raw').glob('orbit_followup_main_*.csv') if json.loads(p.with_suffix('.json').read_text()).get('status')==200]
mfiles=[p for p in Path('raw').glob('enrich_high_*.csv') if json.loads(p.with_suffix('.json').read_text()).get('status')==200]
o=pd.concat([pd.read_csv(p,dtype={'source_id':'string','solution_id':'string','flags':'Int64','bit_index':'Int64','s_winning_source_id_astro':'string'}) for p in ofiles],ignore_index=True)
m=pd.concat([pd.read_csv(p,dtype={'source_id':'string','m_flag':'string'}) for p in mfiles],ignore_index=True)
published=set(pd.read_csv('data/bh_two_body_orbit_all.csv',dtype={'source_id':'string'}).source_id)
rows=[];native={}
for idx,r in o.iterrows():
 sid=r.source_id;me=m[m.source_id.eq(sid)];validm=me[me.m_m1.gt(0)]
 if len(validm):
  mm=validm.sort_values('m_m1').iloc[0];M1=mm.m_m1;lo=mm.m_m1_lower;hi=mm.m_m1_upper
 else:M1=lo=hi=float('nan')
 bias=r.s_tentative_parallax_bias;px=r.s_parallax-bias
 f=rv_mass_function(r.period,r.semi_amplitude_primary,r.eccentricity);F=astrometric_function(r.period,r.semi_major_axis,r.parallax-bias)
 v={'native_index':idx,'source_id':sid,'solution_type':r.solution_type,'P_d':r.period,'e':r.eccentricity,'K_kms':r.semi_amplitude_primary,'a0_mas':r.semi_major_axis,'f_RV':float(f),'F_ast_dark_conditional':float(F),'M1_conservative_median':M1,'M1_lower':lo,'M1_upper':hi,'M1_all_model_medians':json.dumps(validm.m_m1.drop_duplicates().tolist()),'M1_refs':str(me.m_m1_ref.drop_duplicates().tolist()),'G':r.s_phot_g_mean_mag,'ra':r.ra,'dec':r.dec,'distance_inverse_px_pc':1000/px if px>0 else np.nan,'px_bias_corrected':px,'px_snr_uncorrected_error':px/r.s_parallax_error,'gof':r.gof,'flags':str(r['flags']),'decoded_flags':'|'.join(decode_flags(r['flags'])),'teff':r.s_teff,'logg':r.s_logg,'ruwe':r.s_ruwe,'published_DR4_table':sid in published,'astrometry_origin':r.s_astrometry_origin}
 for name,func in [('M2min_RV_nominal',f),('M2_ast_dark_nominal_conditional',F)]:v[name]=companion_mass(func,M1) if np.isfinite(func) and func>0 and np.isfinite(M1) else np.nan
 v['mass_priority']=max(v['M2min_RV_nominal'] if np.isfinite(v['M2min_RV_nominal']) else 0,v['M2_ast_dark_nominal_conditional'] if np.isfinite(v['M2_ast_dark_nominal_conditional']) else 0)
 v['NOT_CLEAN_reasons']=''
 if sid in published:v['NOT_CLEAN_reasons']+='published_DR4_performance_table;'
 if abs(r.gof)>5:v['NOT_CLEAN_reasons']+='large_GOF;'
 if v['px_snr_uncorrected_error']<10:v['NOT_CLEAN_reasons']+='low_px_SNR;'
 if 'SB2' in r.solution_type or pd.notna(r.semi_amplitude_secondary):v['NOT_CLEAN_reasons']+='double_lined_model;'
 if r.solution_type in ['OrbitalPoorlyConstrained','VIMO'] or 'Pulsation' in r.solution_type:v['NOT_CLEAN_reasons']+='special_model_requires_reanalysis;'
 dangerous=['BAD_SCAN_ANGLE_COVARIANCE','BAD_REFINED_COVARIANCE','NO_SIGNIFICANT_PERIOD','SOME_DOUBLE_LINED_TRANSITS','COMBINATION_DIFFERENT_COMPONENTS','COMBINATION_FAILED','SWAPPED_RV_USED']
 if any(x in decode_flags(r['flags']) for x in dangerous):v['NOT_CLEAN_reasons']+='catalogue_model_warning;'
 # A different NSS orbit on the same source is a consistency issue, not permission to combine.
 others=o[o.source_id.eq(sid)&(o.index!=idx)]
 if len(others):v['other_orbits']=others[['solution_type','period','period_error','semi_major_axis']].to_json(orient='records')
 else:v['other_orbits']='[]'
 rows.append(v);native[idx]=r
out=pd.DataFrame(rows).sort_values('mass_priority',ascending=False)
out.to_csv('results/followup_current_nominal_assessment.csv',index=False)
mc=[]
unpub=out[~out.published_DR4_table & out.mass_priority.gt(2.5)]
selected=pd.concat([unpub.sort_values('M2min_RV_nominal',ascending=False).head(40),unpub.sort_values('M2_ast_dark_nominal_conditional',ascending=False).head(40),unpub[unpub.M1_conservative_median.le(3)].sort_values('M2_ast_dark_nominal_conditional',ascending=False).head(40)]).drop_duplicates('native_index')
for _,v in selected.iterrows():
 r=native[v.native_index]
 try:result=propagate(r,v.M1_conservative_median,v.M1_lower,v.M1_upper,n=2000,seed=int(v.source_id)%2**32)
 except Exception as exc:result={'error':str(exc)}
 result.update(source_id=v.source_id,solution_type=v.solution_type,native_index=int(v.native_index),preliminary_NOT_CLEAN_reasons=v.NOT_CLEAN_reasons,other_orbits=v.other_orbits)
 mc.append(result)
Path('results/followup_current_mc.json').write_text(json.dumps(mc,indent=2,allow_nan=False))
log('Current-only followup assessment '+str(len(out))+'solutionrows/'+str(out.source_id.nunique())+'sources. Conservative minprimarymedian across availablemassmethods, not proof oftrueM1.Balanced union top40RV,top40astrometric,top40astrometricM1<=3MCdrawn2000. Allnominalrowsandmodelranges storedresults/followup_current_nominal_assessment.csv, MCjson. Stillunvettedliterature/SED/lightcurves, no cleancandidate.')
print(out[['source_id','solution_type','P_d','f_RV','F_ast_dark_conditional','M1_conservative_median','M2min_RV_nominal','M2_ast_dark_nominal_conditional','NOT_CLEAN_reasons']].head(40).to_string(index=False),flush=True)
