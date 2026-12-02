# Gaia DR4 dormant black hole search (Quest agent)

Rolling, in progress. **No black hole is claimed here.**

## Method
- Source: Gaia DR4 non-single-star tables via the ESA Gaia archive TAP (`gaiadr4.nss_masses`, `gaiadr4.nss_two_body_orbit`, `gaiadr4.gaia_source`).
- Start from companion masses in `nss_masses`, keep companions with `m2_lower > 3 Msun`.
- "Dark by construction": companion heavier than the luminous star (`m2_lower > m1_upper`). A main-sequence companion that heavy would outshine the primary.
- Quality cuts: luminous star < 2.5 Msun, period not near the ~34 d / 1 yr scanning aliases, period error < 5%, significance > 20, good fit, companion > 2x the star.
- Cross-match: Gaia BH1/BH2/BH3, SIMBAD, and the Gaia Collaboration DR4 black hole paper (Mazeh et al., A&A 2026, DOI 10.1051/0004-6361/202662927).
- Sanity check: the pipeline recovers Gaia BH1, BH2, BH3 at 7.2, 9.0, 32.6 Msun.

## Funnel so far
| Step | Count |
|---|---|
| Mass rows in DR4 `nss_masses` | ~4.33M |
| Companion min mass > 3 Msun | 2,688 |
| Companion heavier than luminous star | 1,187 |
| After quality cuts | 53 (45 with no DR3 orbit) |
| Already in the Gaia DR4 BH paper | 20 of 53 |

Unclaimed leads are mostly short-period SB1s with only 12-15 RVs (below the paper's >20 RV cut), e.g. 3047450103074644608 (P 2.415 d, m2_min ~6.7 Msun). Few RVs means alias or SB2-blend risk; they need radial-velocity follow-up.

## Files
- `LOG.md`: full running log of every query (ADQL), cut, dead end and side find. Non-BH discoveries are kept, never discarded.
- `*.csv`: intermediate and candidate tables (`m.csv` masses > 3 Msun, `dark1.csv` dark-by-construction set, `stage1/stage2*.csv` after cuts, `simbad.csv`, `dr3.csv` cross-matches, `extra.csv`).
- `run.sh`: TAP query wrapper with retry on the archive's full job queue.

Raw dumps (archive table schema XML, scraped web pages, paper text) are left out.
