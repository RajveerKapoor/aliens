# Gaia DR4 dormant BH candidate search: activity log
Date: 2026-12-02 (UTC), run by Concierge task agent

## Outcome
No data access. No candidates, no numbers produced.

## Activity
1. web_search "Gaia DR4 release December 2026 non_single_star orbit": returned ESA page
   https://www.cosmos.esa.int/en/web/gaia/dr4-binary-stars
2. web_fetch https://gaia.aip.de/metadata/gaiadr4/ : failed, CRAWL_LIVECRAWL_TIMEOUT
3. web_fetch gaia.aip.de/tap/sync ADQL (TAP_SCHEMA.tables): failed, CRAWL_LIVECRAWL_TIMEOUT
4. web_fetch tapvizier.cds.unistra.fr TAP sync ADQL: failed, CRAWL_TIMEOUT
5. curl -I https://gaia.aip.de/ from workspace shell: timed out after 15 s (no outbound internet)
6. Tools box: no internet, no astropy.

## Findings (from ESA page, unverified beyond that page)
- DR4 described as delivered: 66 months of data, >28 million resolved and unresolved non-single systems (DR3: ~800k).
- ~3.6 million full astrometric orbital solutions, plus ~0.5 million longer-period less-constrained orbits.
- ~3.3 million acceleration and jerk solutions (periods beyond the 5.5 yr baseline).
- 22.8 million resolved physical pairs; ~940,000 triple/quadruple candidates.
- Four channels: resolved, astrometric, spectroscopic, eclipsing, plus combined astro-spectro and multiple orbits.
- Gaia BH3 used as the astrometric-orbit example figure.
- Not confirmed: exact Dec 2 release date, archive or mirror being live.

## Method planned (not run)
Mass function: f(M2) = P K^3 (1-e^2)^1.5 / (2 pi G) = M2^3 sin^3 i / (M1+M2)^2
Astrometric: a0 (photocentre) with parallax gives a0 in AU, then f = (a0/plx_AU)^3 / P_yr^2 (Msun), valid when companion is dark.
Then solve M2,min for i=90 using M1 from FLAME/GSP-Phot; keep M2,min > 3 Msun; apply the false-positive cuts and crossmatches from the request.

## Next step
Needs an environment with real TAP access (user's machine, or Kat/Fo if they have it).

## Update 11:35 UTC
- web_search (not fetch) surfaced real column lists from https://gaia.aip.de/metadata/gaiadr4/nss_two_body_orbit/ and .../nss_two_body_orbit_supp/ . Verified columns listed in gaia_dr4_adql.sql.
- Notable: mass_function is float[] (array) in DR4; semi_amplitude_primary exists; semi_major_axis is in mas (photocentre).
- Built files: gaia_dr4_adql.sql, mass_filter.py (stdlib), false_positive_checklist.md. Script smoke-tested on made-up numbers only; not validated against a known BH. ADQL never executed (no TAP access).
- Unverified: solution_type strings, gaia_source/FLAME names, gof/significance thresholds, a-priori ADQL POWER() support on AIP TAP.
- Alias flag is only a flag (25-63 d, x2, /2), not a cut.

## Update 11:37 UTC: side findings policy
Rajveer wants side findings (stars, neutron stars, etc.) recorded for cross-checking Kat's survivors.
Side findings so far: none, since no orbit data has been reachable. Neutron-star candidates would be M2,min ~1.2-3 Msun dark companions; mass_filter.py currently drops M2,min <= 3, so lower the cut to 1.0 for a side list when data exists.
