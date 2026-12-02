#!/bin/bash
cd /tmp/quest/agent/gaia
ids="3040853583061949056,4068987763522601344,1971552308580001792,2027101594525526656,6709711438692368896,5495274698044307584,5482419311171495808,3026648717467471872,4165773996847169920,4096141685013622656,1107730481491145216"
./run.sh "SELECT o.source_id,o.solution_type,o.period,o.semi_major_axis,o.semi_major_axis_error,o.parallax,o.parallax_error,o.significance,o.gof,o.eccentricity,s.astro_scanangle_ampl35_over_error FROM gaiadr4.nss_two_body_orbit AS o LEFT JOIN gaiadr4.spurious_signal AS s ON s.source_id=o.source_id WHERE o.source_id IN ($ids)" extra.csv
./run.sh "SELECT source_id,combination_method,m1,m2,m2_lower,m2_upper,fluxratio FROM gaiadr4.nss_masses WHERE source_id IN ($ids)" extram.csv
./run.sh "SELECT o.source_id,o.period,o.period_error,o.semi_major_axis,o.semi_major_axis_error,o.parallax,o.parallax_error,o.significance,o.gof,o.eccentricity,POWER(o.semi_major_axis/o.parallax,3)/POWER(o.period/365.25,2) AS fma,g.phot_g_mean_mag,g.bp_rp FROM gaiadr4.nss_two_body_orbit AS o JOIN gaiadr4.gaia_source AS g ON g.source_id=o.source_id WHERE o.solution_type='OrbitalPoorlyConstrained' AND o.parallax>0 AND POWER(o.semi_major_axis/o.parallax,3)/POWER(o.period/365.25,2)>2" opc.csv
echo DONE > bg.done
