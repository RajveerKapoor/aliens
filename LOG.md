# Gaia DR4 black-hole candidate search log (task agent, eighth searcher)
Times IST, 2 Dec 2026.

- 17:04 Task start. Confirmed via ESA cosmos page: Gaia DR4 released 2 Dec 2026 ~12:00 CET (https://www.cosmos.esa.int/web/gaia/data-release-4).
- 17:04 web_fetch to ESA TAP sync: CRAWL_LIVECRAWL_TIMEOUT (fetch tool cannot reach TAP). Switched to cloud browser lease, same-origin fetch from gea.esac.esa.int.
- 17:05 TAP sync POST (list gaiadr4 tables): HTTP 429, "anonymous user reached max 50 jobs in queue". Archive is saturated on release day. Dead end for the moment, retrying / trying mirrors.
- 17:05 Retried TAP: first retry HTTP 200 (table list OK: gaiadr4.nss_* tables exist, e.g. nss_two_body_orbit family, nss_orbital_alternative_validation_criteria_*), then 429 again. Queue limit is per anonymous user, shared pool; will space out queries.
- 17:06 SIDE FINDING (important for novelty): Gaia Collaboration published TODAY "Gaia DR4: Dormant black holes discovered in binaries", A&A doi 10.1051/0004-6361/202662927. 23 new dormant BHs + BH1/2/3 = 26 total. Includes 37 Msun BH (largest dormant), and a 10 Msun BH + white dwarf at ~650 ly. El-Badry: paper "just skimmed the most obvious examples", more likely hidden deeper. Sources: https://www.sciencenews.org/article/gaia-spotted-26-hidden-black-holes-star , https://www.esa.int/es/media/about-us/directorates/science/gaia/gaia-s-new-data-release-reveals-23-dormant-black-holes
  => Any candidate I report must be checked against those 26 (list not yet obtained) so it is not a duplicate.
- 17:06 SIDE: Zenodo record 10.5281/zenodo.24144122 (2026-11-11) "Forecast for Gaia DR4: dormant black-hole candidates in binaries, fixed before the release" exists (someone's pre-registered forecast; not yet read). Also IOP paper "Gaia DR3 Compact Binary Candidates Constrained by Radial Velocity Measurements" (10.3847/1538-4357/aeaee6).
- 17:06 TAP works from cloud browser (same-origin POST to https://gea.esac.esa.int/tap-server/tap/sync). Rate: bursts trigger 429 (anon 50-job queue), so single spaced queries with retry.
- 17:06 Query 1: gaiadr4.nss_two_body_orbit, photocentre mass function f=a0^3/P^2 > 3 Msun, plx/err>20, a0 S/N>10, P 50-3000 d. 43 rows (raw output /tmp r1 - key rows below). Top rows are mostly already in the official table (see next).
- 17:07 KEY DISCOVERY: ESA published an official BH candidate table gaiadr4.bh_two_body_orbit (126 rows, ids Gaia-BHOI-001..126). confidence_level 1 = 26 named BHs Gaia-BH1..BH26 (the 26 announced; BH1/2/3 older). confidence 2 = ~27 tentative unnamed candidates (not announced as BHs). confidence 3 = refuted w/ reason (bad bootstrap, inconsistent with RV, eclipsing, too large scan-angle signal, luminous companion, no astrometric signal, refuted in literature, implausibly large eccentricity).
  Named source_ids (conf 1): BH1 4373465352415301632, BH2 5870569352746779008, BH3 4318465066420528000, BH4 6081751760764752640 (P=1.88 d, m2 8.3), BH5 269409795101728128, BH6 482419939396318208 (sdB), BH7 1107730481491145216, BH8 1857856724589659776, BH9 1967933059893033472, BH10 2047645660063606144 (sdB), BH11 2078568806098099840, BH12 2898663433685425024, BH13 3454703849879783936, BH14 4103755493819511168, BH15 4144158418573343744 (37.4 Msun, LPV), BH16 4235627310590648832, BH17 4306674419080509312, BH18 4631221011454900864, BH19 4649839827835173120, BH20 4794771545020267136, BH21 4967649197068254080 (visible star WD, ~650ly one), BH22 5318768172295153664, BH23 5370984769776187008, BH24 5599968713481553664, BH25 5842914917272391424, BH26 6905816175086865792.
  Interesting: BH4 P=1.88d is very short; note.
- 17:07 Conf-2 (tentative, already public in Gaia table, NOT novel discoveries) best by companion mass (m2, lower-upper): BHOI-123 src 6907829587034411520 m2 4.46 (3.85-5.14) G11.06 plx1.92 P125d; BHOI-059 src 2232326539342829056 m2 8.09 (7.60-8.57) m1 3.9 P142d; BHOI-094 src 5308892530675338752 m2 9.84 (9.23-10.6) m1 5.6 P186d; BHOI-039 src 2008025716301531392 m2 7.69 (7.37-8.01) m1 6.0 P2324d; BHOI-045 src 2068093312135791744 m2 7.41 (6.99-7.86) LPV; BHOI-097 src 5336782399021286784 m2 6.06 m1 4.1 G8.8 P70d; BHOI-126 src 4050270953275933440 m2 6.64 (4.8-8.8); BHOI-044, 041, 057, 037, 075, 085 (m2 8-18, all red/LPV-ish hosts, weaker).
  Full conf1/2 table saved to bhoi_conf1_2.txt (in this repo)
- 17:07 Query-1 sources NOT in the BHOI table (genuinely outside Gaia's list, still need vetting): 5865217647344332928 (P2232d, f=4.8), 5258280842214814336 (P2003, f=4.3), 5542086921008066560 (P1246, f=3.5), 5522102060223526528 (P549, f=3.5), 2165577215661667840 (AstroSpectroSB1, P453, f=3.5). Next: vet with gaia_source (G, colour, RUWE), RV, luminosity.
- 17:08-17:12 Vetting query (gaia_source for 5 outside-table sources) repeatedly 429 / timing out. Archive anon queue saturated on release day (shared "anonymous" pool, not my own jobs: my async job list is empty). Running a long-retry background job (vet, SB1 spectroscopic list, vari_compact_companion).
- 17:07 User guidance logged: black hole is the target; log every discovery of any kind (stars, NS, WD, etc.) here.
- 17:15 Vetting result for the 5 sources outside Gaia's BHOI table (gaia_source; RUWE empty in this table): 
  5522102060223526528 G=11.90 BP-RP=0.93 plx/err 26 RV 44.1 km/s
  2165577215661667840 G=11.13 BP-RP=2.40 plx/err 32 RV -45.5
  5542086921008066560 G=12.51 BP-RP=1.92 plx/err 22 RV 61.0
  5258280842214814336 G=11.43 BP-RP=1.89 plx/err 21 RV 8.4
  5865217647344332928 G=12.04 BP-RP=2.43 plx/err 23 RV -25.9
  All have parallax 0.13-0.19 mas (5-8 kpc) so absolute G is about -2 to 0: luminous red giants/bright stars. Photocentre-based mass function is unreliable for luminous giants (luminous companions/variability). Judgement: NOT clean BH candidates; logged as dead ends/weak leads, not claimable.
- 17:25 SIDE FINDING: gaiadr4.vari_compact_companion has 100 rows (ellipsoidal variables with a compact-companion model; periods ~0.25-0.4 d, e.g. src 884236532484650752 P=0.2713 d, 1788768258612441088 P=0.3109 d, 3951441522310574976 P=0.256 d). These are short-period ellipsoidal variables, candidates for WD/NS/low-mass compact companions, NOT BH-grade (no dynamical mass lower limit >3 Msun). Not vetted further. Raw rows kept in the browser session only (not saved).
- 17:25 Spectroscopic-SB1 high-mass-function list query (nss_two_body_orbit, SB1 solution types): 40 retries all 429. Retrying once more.
- 17:25 SIDE: archive is the bottleneck: ESA anonymous TAP queue throttles all users together on release day; a logged-in ESA account would have its own queue (not attempted, no ESA login on file for the user).
STATUS: No genuinely new (unpublished, non-Gaia-listed) BH candidate found yet. Strongest items are in Gaia's own public table.
- 17:28 User (via main): "Keep hunting", continue outside Gaia's list.
- 17:30-17:35 Long-retry background job (cloud browser lease L-bi76kzxyy4ps5rbwwgj3zzplclgwsslh, tab 1, window.__r3) running: SB1 high-mass-function list, relaxed astrometric mass function (plx S/N>5), nss_masses. Still 429 throughout. Wake set for ~17:40 to collect, vet against BHOI table, and report only a real result or blocker.
- 17:55 Long-retry job returned nothing in 25 min: ESA anonymous TAP queue still 429 for every query (SB1 high mass function, relaxed astrometric f, nss_masses). Lease released. Outside-the-table search not completed. Data in hand: full BHOI table (126 rows), 43-row astrometric-f list, 5 vetted outside-table sources (red giants, not claimable), vari_compact_companion (100 rows).
- Next steps when the queue clears (or with an ESA archive login): (1) SB1 spectroscopic orbits with mass_function>3 not in BHOI; (2) nss_masses; (3) nss_acceleration_astro for long-period dark companions; (4) cross-match with known X-ray/NS lists.
- 18:06-18:14 Wake attempt. 20 TAP tries: sb1 query 429 x~17 plus a few HTTP 500 (server error, may be query-specific); relaxed astrometric query (Orbital, plx S/N>5, a0 S/N>5, P 20-3000 d, f>4) got through: 72 rows, 9 not in BHOI table. Two already vetted (red giants). Seven new, vetted with gaia_source:
  5340530629846883456 G12.65 BP-RP1.27 plx0.135 (S/N 15) RV -6.3
  1859270249868701056 G13.70 BP-RP2.33 plx0.100 (S/N 9) RV -70.7
  4150088638876901888 G12.68 BP-RP2.48 plx0.129 (S/N 12) RV 8.4
  5256805503783961472 G14.96 BP-RP2.61 plx0.157 (S/N 11) RV -26.5
  2174950822855561984 G12.43 BP-RP1.41 plx0.109 (S/N 14) no RV
  5605647725392590464 G12.73 BP-RP1.74 plx0.089 (S/N 15) RV 86.3
  4117287385183501696 G12.72 BP-RP1.55 plx0.100 (S/N 9) RV 18.3
  All at 7-11 kpc: absolute G about -2 to -3, luminous red giants. Photocentre mass function is not trustworthy there (luminous, variable). Not claimable. Dead ends.
- Pending: SB1 spectroscopic mass-function query still blocked (429/500), nss_masses, nss_acceleration_astro. Lease released. Next wake in 30 min.
- 18:36-18:45 Wake attempt: ~50 TAP tries (solution-type count, SB1 mass_function>3 list): all 429, occasional HTTP 500. Nothing returned. Lease released. Backed wake interval off to 60 min. Pending: SB1 list, nss_masses, nss_acceleration_astro.
- 19:34-19:40 Wake attempt: 30 tries of the SB1 mass_function>3 query, all 429. Lease released. Wake interval backed off to 120 min. Pending: SB1 list, nss_masses, nss_acceleration_astro.
- 20:17-20:22 Wake attempt: SB1 query 12 tries, nss_masses 9+ tries, all 429. Lease released. Next wake in ~2 h (interval 120 min, max back-off).
- 22:18-22:22 Wake attempt: SB1 mass_function>3 query, 20 tries, all 429. Lease released. Next wake ~00:20 IST.
- 00:18-00:22 (3 Dec) Wake attempt: SB1 query 20 tries, all 429. Lease released. Pattern: since 18:14 IST on 2 Dec only the one relaxed astrometric query got through; SB1 list has never returned (429, sometimes 500). Next wake ~02:20 IST.
- 02:18-02:23 (3 Dec) Wake attempt: SB1 query 20 tries, all 429. Lease released. Next wake ~04:20 IST.
- 04:19-04:23 (3 Dec) Wake attempt: SB1 query 20 tries, all 429. Lease released. Next wake ~06:20 IST.
- 06:19-06:23 (3 Dec) Wake attempt: SB1 query 20 tries, all 429. Lease released. Next wake ~08:20 IST.
- 08:20-08:23 (3 Dec) Wake attempt: SB1 query 20 tries, all 429. Lease released. Next wake ~10:20 IST.
- 10:20-10:24 (3 Dec) Wake attempt: SB1 query 20 tries, all 429. Lease released. Next wake ~12:20 IST.
- 12:21-12:25 (3 Dec) Wake attempt: SB1 query 20 tries, all 429. Lease released. Next wake ~14:20 IST.
- 14:21-14:26 (3 Dec) Wake attempt: SB1 query 20 tries, all 429. Lease released. Next wake ~16:20 IST (worker lifetime ends 17:04 IST).
- 16:22-16:26 (3 Dec) FINAL wake: SB1 query 20 tries, all 429. Lease released, recurring wake deleted (agent lifetime ends 17:04 IST). Search outside Gaia's own BH table NOT completed. Unrun: SB1 spectroscopic list, nss_masses, nss_acceleration_astro. Retry needs a less loaded archive or an ESA login.
