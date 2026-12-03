# Kat's Gaia DR4 dormant black hole search

A rolling log, queries, scripts, and intermediate results from Kat's search for dormant black hole candidates in Gaia DR4. The search uses the ARI Heidelberg TAP mirror and targets approximately 5.9 million main `nss_two_body_orbit` solutions. The 126 systems in the DR4 release paper are excluded from the new-candidate search.

An initial download hit a 1 million row cap; a partitioned re-pull is underway. The analysis applies the Gaia parallax zero-point correction. No clean new candidate has been established yet, and candidates need radial velocity follow-up. Intermediate results and coverage are provisional; see `LOG.md` for the full, append-only record and limitations.

The full 87 MB shortlist CSV is kept off-repo and is available on request.
