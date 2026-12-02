# aliens

Hunting for black-hole candidates in ESA's Gaia DR4 (released 2 Dec 2026).

This repo is a rolling log of the search: every query, finding, side discovery and dead end while digging through the DR4 non-single-star tables for dark companions.

The live log is on the open pull request. It keeps getting updated as the search continues.

## Context

- Gaia DR4 shipped its own candidate table, `gaiadr4.bh_two_body_orbit` (126 rows): 26 named dormant black holes (confidence 1), ~27 tentative candidates (confidence 2), and refuted systems (confidence 3). Anything in that table is already public.
- The hunt here is for plausible candidates *outside* that table.
- ESA's anonymous TAP queue is saturated on release day (HTTP 429 for most queries), so progress is slow and every attempt is logged.
