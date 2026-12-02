# Gaia DR4 dormant-BH search — running log
Started 2026-12-02 ~17:03 IST. Archive: gea.esac.esa.int/tap-server (anonymous TAP sync, CSV).

## Step 0: table discovery
- `/tap/tables` lists DR4 NSS tables: nss_two_body_orbit, nss_masses (+_supp), nss_acceleration_astro, nss_multiple_orbits, nss_non_linear_spectro, nss_resolved_pair, nss_vim_fl, nss_orbital_alternative_validation_criteria_*. Epoch tables all_source_astrometry / all_source_rvs also present (not used yet: heavy).
- nss_masses columns: m1, m2 (+lower/upper), fluxratio, combination_method, m1_ref, flag.

## Queries
1. `SELECT COUNT(*) FROM gaiadr4.nss_two_body_orbit` / `... nss_masses` → 429 error: anonymous queue full (50 jobs, shared). DEAD END, retried later with a backoff loop (run.sh, 30 s sleep, up to 40 tries).
2. `SELECT combination_method, COUNT(*) FROM gaiadr4.nss_masses GROUP BY combination_method` → total ~4.33M mass rows. ORBITAL_M1 3,548,430; SB1_M1 265,031; ASTROSPECTROSB1_M1 240,410; ORBITAL_LIA_M1 169,884; ORBITAL_SB1_M1 83,275; SB2_M1 6,200; ECLIPSINGSPECTROSB1_M1 5,730; ASTROSPECTROSB2 1,117; PAIR_M1 1,123; ECLIPSING_SB1_M1 768; ORBITAL_SB2 631; ECLIPSINGSPECTROSB2 423; VIMO_M2 150; ECLIPSING_SB2 89; VIMO_M1 39.
3. `SELECT COUNT(*) FROM gaiadr4.nss_masses WHERE m2_lower>3` → 2,688.
4. Joined masses+orbit+gaia_source ON solution_id AND source_id WHERE m2_lower>3 → 0 rows. Join on solution_id fails (masses solution_id differs per row from orbit solution_id?). DEAD END; switched to source_id joins.
5. `SELECT * FROM gaiadr4.nss_masses WHERE m2_lower>3` → 2,688 rows (m.csv). Methods: SB1_M1 1186, ASTROSPECTROSB1_M1 593, ORBITAL_M1 518, ORBITAL_SB1_M1 136, ORBITAL_LIA_M1 96, ECLIPSINGSPECTROSB1_M1 51, PAIR_M1 44, ECLIPSING_SB1_M1 36, SB2_M1 14, ORBITAL_SB2 5, ASTROSPECTROSB2 4, ECLIPSINGSPECTROSB2 3, VIMO 2.
   - Note: median m1 for most methods is 4-6 Msun: a 3.5 Msun companion to a B star is ordinary, not a BH sign.
## Cut A: "companion heavier than the luminous star" (dark by construction: a MS companion heavier than the primary would outshine it)
   m2_lower > m1_upper → 1,187 (dark1.csv). Of these m1_upper<2.5 → 662 (SB1_M1 428, ORBITAL_M1 92, ASTROSPECTROSB1_M1 51, PAIR_M1 44, ORBITAL_LIA_M1 22, ORBITAL_SB1_M1 17, ECL 8).
6. Orbit+photometry for those 1,187 source_ids + Gaia BH1/2/3 ids: `SELECT o.source_id,o.solution_id,o.solution_type,o.period,o.period_error,o.eccentricity,...,o.significance,o.gof,o.parallax,o.parallax_error,o.semi_amplitude_primary,o.mass_function,o.rv_n_good_obs_primary,o.flags,s.ra,s.dec,s.phot_g_mean_mag,s.bp_rp,s.ruwe FROM gaiadr4.nss_two_body_orbit o JOIN gaiadr4.gaia_source s ON s.source_id=o.source_id WHERE o.source_id IN (...)` in 2 chunks → 1,278 orbit rows.

## Physical cuts (stage1 → stage2)
Merged mass rows with orbit rows of compatible solution type (by source_id). Funnel (unique sources):
1187 m2_lower>m1_upper → 1111 with matching orbit (PAIR_M1 dropped: resolved pairs, no orbit) → 589 m1_upper<2.5 → 545 period not in 28–40 d or 330–400 d alias windows → 523 period_error/period<5% → 144 significance>20 → 109 |gof|<3 → **53 with m2_lower > 2×m1_upper** (rules out a hidden inner pair of MS stars; same criterion the Gaia team uses).
- Fetched gaia_source parallax/phot/ruwe for the 53 (`SELECT source_id,parallax,parallax_error,phot_g_mean_mag,bp_rp,ruwe,radial_velocity,l,b FROM gaiadr4.gaia_source WHERE source_id IN (...)`).
- DATA NOTE: sources with astrometric orbit solutions have ruwe = NaN in DR4 gaia_source.
- `SELECT source_id,nss_solution_type,period,... FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (...)` (first try failed: no mass_function column in DR3) → 8 of 53 had a DR3 orbit; 45 are new in DR4.
- SIMBAD: CDS Strasbourg TAP returned 404 page (down). Harvard mirror worked: 22 of 53 have SIMBAD entries.

## Validation
Pipeline recovers all three known Gaia BHs with sane masses: BH1 4373465352415301632 m2=7.2 [4.75–10.6] (lit 9.6), BH2 5870569352746779008 m2=8.97 [7.6–10.5] (lit 8.9), BH3 4318465066420528000 m2=32.6 [30.9–34.3] (lit 33; paper now says 31).

## KEY FINDING: Gaia collaboration already published DR4 BHs today
- cosmos.esa.int/web/gaia/dr4-black-holes: 23 new BHs + 111 candidates, paper "Gaia DR4: Dormant black holes discovered in binaries" (Gaia Collab., Mazeh et al., A&A 2026, DOI 10.1051/0004-6361/202662927). Gaia BH21 at ~200 pc (WD companion), BH15 37 Msun, BH4 P=1.88 d.
- Scraped paper PDF (firecrawl; arXiv API and direct aanda curl were 403) → 48 Gaia source_ids in text (paper_ids.txt).
- **20 of my 53 are in the paper** (incl. BH1/2/3, 2898663433685425024, 6905816175086865792 at 300 pc, 4306674419080509312 = BH17 P=21.6 d, 4254464831022874240 'potentially unreliable', 2170359438392059776 refuted as luminous companion).
- Paper's scope (their words): only solution_type Orbital, SB1, AstroSpectroSB1. SB1 cuts: significance>20, rv_n_good_obs_primary>20, grvs_mag<13.5, M2min>5, 3σ mass test, M2min>2M1. NOT considered: OrbitalPoorlyConstrained (25 with fM>2 "can be assessed with RV follow-up", not pursued), acceleration solutions, spectroscopic trends, multiple orbits, resolved pairs, eclipsing-spectro, SB1 with ≤20 RVs or fainter grvs.

## Interesting non-BH finds (kept)
- 440950243448389760: SB1, P=2104 d, K=41.9, 51 RVs, m2_min=17.7, m1=1.75, d≈2.0 kpc, ruwe=1.03. Predicted photocentre orbit ≈3.9 mas, yet no astrometric signal → SB1 almost surely spurious or companion not massive. Probably one of the paper's 3 SB1s "ruled out due to expected astrometric motion".
- 4685912300430957696 (ISO-MCMS J005539.0-730850, SMC red supergiant-ish): negative parallax (−0.026 mas), yet nss_masses gives m1=1.26 → mass pipeline used nonsense distance. Data issue.
- 3316078695157768448 (BD+01 1148, G=5.7, "**" double star, ruwe 8.2): SB1 m2_min 3.6 — bright/resolved-pair artefact likely.
- 6000420920026118656 (EV Lup): SB1 m2_min 3.0 but no parallax in gaia_source.
- Short-period SB1s with only 12–15 RVs and K 150–280 km/s on A/F stars: 3047450103074644608 (P 2.415 d K 276 m2min 6.7), 5875732418853889024 (P 2.96 K 214), 3132603018036157696 (P 3.49 K 219), 3113025423229689472 (P 3.83 K 193), 5853912919803469568 (P 5.04 K 178), 450870518388482560 (P 12.1 e .66 K 186), 4103517930549258624 (P 15.0 K 153). Below paper's RV-count cut; classic sparse-RV alias/SB2-blend failure mode, but BH4-like (P 1.88 d K 320) if real.
- Emission-line primaries (Be-impostor risk): 3315976264481372544 (Em*), 3026648717467471872 HD 59771 (Em*), 4068987763522601344 (Pe*).
- Eclipsing binaries with high 'm2': 5521130710416152704 HD 69820 (EB*), 5850193237592455552 (EB*) → eclipses exclude BH.

## Status 18:45 IST
- Done since 17:23: paper cross-match (20/53 already published), orbit+spurious_signal check for 11 non-paper astrometric/LIA sources (extra.csv), verdicts written, candidate CSV saved: gaia_dr4_bh_candidates.csv.
- Astrometric mass function check (fMa=(a0/plx)^3/P_yr^2): LIA-method masses for 3040853583061949056 (fMa 0.18), 4068987763522601344 (0.13), 1971552308580001792 (0.19) are NOT backed by their published Orbital solutions → data inconsistency in nss_masses LIA rows, not BHs. 4096141685013622656 fMa 0.20, 4165773996847169920 0.99, 6709711438692368896 0.51, 2027101594525526656 1.42 → not BH-level.
- Side find: 3 astrometric "high-mass" orbits cluster at P≈85–90 d: 5495274698044307584 (P 84.6, fMa 4.07, scan-angle signal 2.86), 5482419311171495808 (P 86.4, fMa 3.82), 3026648717467471872 (P 89.9, fMa 2.68, scan-angle 5.36 >5 → unreliable by Gaia criterion). Period clustering smells like a scan-law beat period; first two not in the paper's named list, likely among its 60 'unreliable'.
- Leftover unvetted: 8 SB1 orbits with ≤20 RVs (below the Gaia team's >20 cut), e.g. 3047450103074644608 P 2.415 d K 276 m2min 6.7; 4103517930549258624 P 15.0 d K 153 m2min 5.5. Unvetted ≠ candidates; sparse-RV aliases are the usual failure.
- RUNNING: OrbitalPoorlyConstrained search (fMa>2), the class the paper explicitly did not pursue. BLOCKER: Gaia archive anonymous queue full (50-job cap, release day) since ~17:45; retry loop running every 30 s.

## Angle 2: OrbitalPoorlyConstrained (the paper did not pursue these). Finished ~19:10 IST
ADQL: `SELECT o.source_id,o.period,o.period_error,o.semi_major_axis,o.semi_major_axis_error,o.parallax,o.parallax_error,o.significance,o.gof,o.eccentricity,POWER(o.semi_major_axis/o.parallax,3)/POWER(o.period/365.25,2) AS fma,g.phot_g_mean_mag,g.bp_rp FROM gaiadr4.nss_two_body_orbit AS o JOIN gaiadr4.gaia_source AS g ON g.source_id=o.source_id WHERE o.solution_type='OrbitalPoorlyConstrained' AND o.parallax>0 AND POWER(o.semi_major_axis/o.parallax,3)/POWER(o.period/365.25,2)>2`
(no parallax-bias correction; the paper got 25 with it, I get 76 without)
Funnel: 76 with fMa>2 → 76 plx/err>10 → 1 with 2σ-lower fMa>3 → 0 with period error <20%. **Nothing credible.**
- Side find: 3437676950252077184 has fMa = 300 Msun (a0 = 17.7±3.7 mas, P = 2596±1100 d, K-dwarf colours, M_G 5.2, d≈1.4 kpc, significance 4.8). The mass is physically absurd, so this is almost surely a partially resolved pair or a spurious fit. It's a data artefact worth noting, not a BH.
- Median fractional period error in this class is 21%, so these orbits really are unconstrained. RV follow-up is the only way to use them.
## Not done
- Acceleration solutions (nss_acceleration_astro): these give no period, so no mass. They can only flag long-period companions for follow-up. Skipped.
- Epoch astrometry refits: skipped because of archive load (anonymous queue full for ~1 h).
## FINAL VERDICT
No credible new BH candidate. All strong hits are already published. Leftovers are refuted, impostors, or unvetted sparse-RV SB1 orbits.
Output: gaia_dr4_bh_candidates.csv (53 rows, each with a verdict); opc.csv (76 OPC rows).
