# False-positive checklist (candidates only until RV follow-up)
Math: SB1: f = 1.0361e-7 * P[d] * K^3[km/s] * (1-e^2)^1.5 (Msun). Astrometric: f = (a0/parallax)^3 / P[yr]^2 with a0 photocentre in mas (dark companion).
1. Giants: RV semi-amplitude explainable by pulsation/jitter (log g < 3, large R); require R and P/K consistent with Roche lobe fit.
2. Scanning-law aliases: periods ~25-63 d and harmonics; require astrometric and RV period agreement.
3. Unphysical f: f > M1 massive or e near 1 or K tiny with huge P.
4. Bad gof/significance (compare against the DR4 doc thresholds, unverified), flags set.
5. Low parallax S/N (<10 spectro, <20 astro).
6. SB2/triple/blend: check other nss tables for the same source_id, RUWE, CCF double peaks.
7. Luminous companion: if M2,min > 3 Msun, a main-sequence star that heavy would be ~100x brighter than a 1 Msun star; compare to SED/Gaia XP. Flag too faint.
8. Crossmatch: SIMBAD, Gaia BH1/2/3, El-Badry 2023/24, arXiv 2207.05086, 2209.00828, 2603.20371, 2608.06453 (not checked by me), new DR4 papers.
9. Light curves: TESS/ZTF/ASAS-SN for photometric period contradicting or matching (ellipsoidal at P or P/2 is expected for real BH; mismatch kills it).
