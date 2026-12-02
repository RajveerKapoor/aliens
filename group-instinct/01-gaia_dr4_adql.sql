-- Gaia@AIP TAP (https://gaia.aip.de), schema gaiadr4. Run async, orbit table only.
-- VERIFIED columns (gaia.aip.de/metadata/gaiadr4/nss_two_body_orbit/): source_id, solution_type, subtype,
--   gof, significance, flags, ra, dec, parallax, parallax_error, period, period_error, eccentricity,
--   inclination, semi_major_axis (mas, photocentre), semi_amplitude_primary (km/s), mass_function (float[], solMass), mass_ratio.
-- UNVERIFIED (check TAP_SCHEMA first): solution_type value strings, gaiadr4.gaia_source column names (ruwe, phot_g_mean_mag, bp_rp),
--   FLAME table/column names for primary mass, and whether mass_function is populated for astrometric solutions.
-- Step 0: list solution types present
SELECT solution_type, COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit GROUP BY solution_type;

-- Step 1: spectroscopic/combined candidates, loose mass-function cut (f > 1 Msun is the usual first pass for M2 > 3 Msun)
SELECT source_id, solution_type, subtype, ra, dec, parallax, parallax_error, period, period_error,
       eccentricity, semi_amplitude_primary, mass_function, gof, significance, flags
FROM gaiadr4.nss_two_body_orbit
WHERE parallax/parallax_error > 10
  AND period BETWEEN 10 AND 3000
  AND semi_amplitude_primary IS NOT NULL
  AND period * POWER(semi_amplitude_primary,3) * POWER(1-eccentricity*eccentricity,1.5) * 1.0361e-7 > 1.0;
-- Step 2: astrometric (no K): pull rows with semi_major_axis, compute f in the script.
SELECT source_id, solution_type, ra, dec, parallax, parallax_error, period, period_error, eccentricity,
       inclination, semi_major_axis, gof, significance, flags
FROM gaiadr4.nss_two_body_orbit
WHERE parallax/parallax_error > 20 AND period BETWEEN 30 AND 3000 AND semi_major_axis IS NOT NULL
  AND POWER(semi_major_axis/parallax,3)/POWER(period/365.25,2) > 1.0;
-- Step 3: join gaia_source for G, RUWE (UNVERIFIED names) and FLAME mass (UNVERIFIED) only for survivors, by source_id list.
