# Gaia DR4 black-hole hunt, 2026-12-02

Status: **partial archive run; no new candidate fully vetted; not a null-result claim.** No candidate note was drafted and nothing was uploaded or published.

## Live-release validation and catalog scope

The official ESA Gaia DR4 black-holes page says DR4 reports 23 new dormant binary black holes, on top of the three previously known systems, and another 111 candidates. ESA separates the latter into 100 binary-system candidates and 11 microlensing candidates. The public page names Gaia BH1 through BH26 as the 26 binary black holes. This means a new independent discovery cannot be claimed merely by reproducing any of those 26 records.

Direct live archive output saved in `bh_rows.csv` and `bh_counts.csv` contains 126 rows from `gaiadr4.bh_two_body_orbit`: 26 rows at confidence level 1, 29 at level 2, and 71 at level 3. The 26 level-1 records are named Gaia-BH1 through Gaia-BH26. The remaining 100 level-2/3 records numerically match ESA's 100 binary-system candidates. Refutation-reason counts in the full 126-row result are blank 55, bad bootstrap 41, RV inconsistency 16, eclipsing 5, excessive scan-angle signal 3, no astrometric signal 3, luminous companion 1, implausibly large eccentricity 1, and literature-refuted 1. This is a **curated release table**, not a complete independent sweep of NSS solutions.

The AIP release metadata reports `gaiadr4.nss_two_body_orbit` has 5,901,111 rows and is 4.2 GB; AIP lists a Data Delivery workflow for epoch products. The old local pipeline is DR3-oriented and was not run blindly on DR4. Live DR4 schema testing showed `solution_type` is the actual NSS type field and the output `mass_function` column is array-valued, so scalar comparisons from the old pipeline are invalid without adapting the calculation.

## Epoch-access/refit sanity check

Anonymous AIP TAP plus Data Delivery succeeded for one known reference system, Gaia BH1 (source_id 4373465352415301632). Raw epoch product is `bh1_epoch_astrometry_test.vot` (188,495 bytes); it contains 67 transit rows. The reproducible code and output are `bh1_epoch_refit.py` and `bh1_epoch_refit.txt`.

The local fit used only CCD observations flagged used by AGIS in along-scan astrometry, with a 0.05 mas uncertainty floor, and fitted the linear five-parameter astrometric model against the same model plus four Thiele-Innes orbital coefficients. Gaia DR4 catalog P and e were fixed; periastron phase was searched on a 128-point grid. It retained 566 CCD observations over 64 transits. The fit recovered a0=2.6146 mas against the table's 2.6510 mas; reduced chi-square fell from 79.24 (null) to 2.95 (orbit). The implied astrometric mass function is 7.94 solar masses, close to the table's 7.66. This is a useful known-system pipeline check, but it is not a blind search and its reduced chi-square remains elevated.

## Why the full search could not be completed

Full-table cuts/aggregations did not complete. ESAC TAP full-scan/aggregation requests returned 503/500 or failed during execution. AIP synchronous NSS aggregation timed out at the database statement limit; later AIP TAP responses returned `429 max connections reached: 10`. AIP's UWS job-list request and a new batch-epoch TAP job creation then timed out (40 seconds). The batch job did not yield a usable job ID. The individual BH1 epoch file was already retrieved and preserved.

The official ESA CDN listing was checked directly: its root currently lists gdr1, gdr2, gdr3, gedr3, and gfpr only; `Gaia/gdr4/` returned an empty listing, so no bulk-table mirror was available there. ARI's TAP endpoint timed out during its one live-access probe. The SSDC website fetch failed certificate validation, so no data were accepted from it. These are recorded failures, not proof that a given catalog row is absent.

Consequently the full 5.9-million-row NSS screen, DR4-specific mass/photometric filters, candidate-by-candidate epoch refits, alias/jitter/triple tests, photometric-period checks, and full literature crossmatch remain unresolved. I have **not** identified an object that passes the corrected every-check standard. This means “no fully vetted candidate from this incomplete run,” not “no candidates exist.” Do not send a Zenodo-ready note or present the official DR4 candidate list as an independent discovery.

## Artifacts and source links

All raw outputs, successful ADQL/CSV query artifacts, failed response bodies, and the BH1 epoch VOTable are under `/home/kit/bh_hunt/dr4/results_2026-12-02/`. The original DR4 pipeline remains unchanged. The current detailed status is also appended to `/home/kit/bh_hunt/PROGRESS.md`.

Official sources: [ESA DR4 black holes](https://www.cosmos.esa.int/web/gaia/dr4-black-holes), [ESA DR4 content and archive access](https://www.cosmos.esa.int/web/gaia/dr4), [Gaia@AIP DR4 metadata](https://gaia.aip.de/metadata/gaiadr4/), [AIP Data Delivery docs](https://gaia.aip.de/cms/services/data-delivery-service/), [Gaia BH1 paper](https://academic.oup.com/mnras/article/518/1/1057/6794289).
