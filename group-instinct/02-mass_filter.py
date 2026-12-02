#!/usr/bin/env python3
"""Stdlib-only mass function + minimum companion mass filter. Usage: mass_filter.py in.csv [M1_default]
Needs CSV columns: source_id,period,eccentricity,parallax, and either semi_amplitude_primary (km/s) or semi_major_axis (mas).
Optional: m1 (Msun, FLAME/GSP-Phot). Candidates only until RV follow-up."""
import csv, sys, math
def f_spec(P_d, K, e): return 1.0361e-7 * P_d * K**3 * (1-e*e)**1.5   # Msun
def f_astro(a0_mas, plx_mas, P_d): return (a0_mas/plx_mas)**3 / (P_d/365.25)**2  # Msun (a0 in AU, P in yr, dark companion)
def m2min(f, m1):
    # solve m2^3/(m1+m2)^2 = f for m2 by bisection (i=90 => minimum)
    lo, hi = 0.0, 1e3
    for _ in range(200):
        mid=(lo+hi)/2
        if mid**3/(m1+mid)**2 < f: lo=mid
        else: hi=mid
    return (lo+hi)/2
def alias(P): # Gaia scanning-law alias zone ~25-63 d and harmonics
    return any(25<=P*k<=63 or 25<=P/k<=63 for k in (1,2))
dm1 = float(sys.argv[2]) if len(sys.argv)>2 else 1.0
out=[]
for r in csv.DictReader(open(sys.argv[1])):
    try:
        P=float(r['period']); e=float(r['eccentricity']); plx=float(r['parallax'])
        m1=float(r.get('m1') or dm1)
        if r.get('semi_amplitude_primary'): f=f_spec(P,float(r['semi_amplitude_primary']),e); kind='SB1'
        else: f=f_astro(float(r['semi_major_axis']),plx,P); kind='astrometric'
        m2=m2min(f,m1)
    except (ValueError,KeyError): continue
    flags=[]
    if alias(P): flags.append('scan-alias-period')
    if m2<=3: continue
    if m2>m1: flags.append('companion heavier than primary: check SED for visibility')
    if float(r.get('ruwe') or 0)>1.4 and kind=='SB1': flags.append('high RUWE')
    out.append((m2,r['source_id'],kind,P,e,f,m1,flags))
out.sort(reverse=True)
print('source_id,type,P_d,e,f_Msun,M1,M2min,flags')
for m2,s,k,P,e,f,m1,fl in out: print(f'{s},{k},{P:.2f},{e:.3f},{f:.3f},{m1:.2f},{m2:.2f},{";".join(fl)}')
if not out: print('no clean candidate')
