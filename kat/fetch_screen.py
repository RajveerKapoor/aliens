from tap import query,log
# Very permissive dynamic pre-screen. Neither quality nor period limits.
# f>=0.01 retains M2>=2.5 for M1<=37 Msun, but cannot establish completeness.
cols='source_id,solution_id,solution_type,subtype,ra,dec,period,period_error,eccentricity,eccentricity_error,parallax,parallax_error,semi_major_axis,semi_major_axis_error,inclination,inclination_error,semi_amplitude_primary,semi_amplitude_primary_error,semi_amplitude_secondary,gof,significance,efficiency,flags,astrometric_n_good_obs_al,rv_n_good_obs_primary,largest_gap_in_phase,conf_spectro_period,bootstrap_probability,mass_function'
for suffix in ['', '_supp']:
 name='nss_two_body_orbit'+suffix
 ast='(semi_major_axis/parallax)*(semi_major_axis/parallax)*(semi_major_axis/parallax)*365.25*365.25/(period*period)'
 rv='0.0000001036149*period*semi_amplitude_primary*semi_amplitude_primary*semi_amplitude_primary*POWER(1-eccentricity*eccentricity,1.5)'
 q=f'SELECT {cols} FROM gaiadr4.{name} WHERE period>0 AND ((parallax>0 AND {ast}>=0.01) OR ({rv}>=0.01))'
 text=query(name+'_screen',q,maxrec=1000000)
 print(name,len(text),text[:1000],flush=True)
