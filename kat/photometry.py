#!/usr/bin/env python3
"""Read-only photometric cross-checks for a small number of Gaia candidates.
No Gaia endpoint is called. Catalogue IDs remain strings. Empty cones do not
establish that a source is non-variable.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
import requests

VIZIER = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
ASASSN_OLD = "https://asas-sn.osu.edu/variables"
ASASSN_V3 = "https://asassn-v3.ifa.hawaii.edu/v3/stars/cone"
CATALOGS = {
    "ztf_periodic": ("J/ApJS/249/18/table2", "ZTF periodic variables, Chen et al. 2020 table 2"),
    "ztf_suspected": ("J/ApJS/249/18/table3", "ZTF suspected variables, Chen et al. 2020 table 3"),
    "asas_sn_2021": ("II/366/catv2021", "ASAS-SN variable-star catalogue, 2021 snapshot"),
}
S = requests.Session()
S.headers.update({"User-Agent": "gaia-bh-photometry-crosscheck/0.1 (read-only research)"})

def stamp():
    return datetime.now(timezone.utc).isoformat()

def fnum(v):
    try:
        if v is None or str(v).strip().lower() in {"", "none", "nan", "--", "masked"}:
            return None
        return float(v)
    except (TypeError, ValueError):
        return None

def propagate(ra, dec, pmra, pmdec, epoch0, epoch1):
    """Great-circle shift from tangent-plane proper motion, no radial velocity."""
    if None in (pmra, pmdec, epoch0, epoch1) or epoch0 == epoch1:
        return ra % 360.0, dec
    a, d = math.radians(ra), math.radians(dec)
    k = math.pi / (180.0 * 3600.0 * 1000.0)
    east = (-math.sin(a), math.cos(a), 0.0)
    north = (-math.sin(d)*math.cos(a), -math.sin(d)*math.sin(a), math.cos(d))
    mu_e, mu_n = pmra*k, pmdec*k
    v = (mu_e*east[0] + mu_n*north[0], mu_e*east[1] + mu_n*north[1], mu_e*east[2] + mu_n*north[2])
    speed = math.sqrt(sum(x*x for x in v))
    if speed == 0:
        return ra % 360.0, dec
    dt, theta = epoch1-epoch0, speed*(epoch1-epoch0)
    u = (math.cos(d)*math.cos(a), math.cos(d)*math.sin(a), math.sin(d))
    q = tuple(x/speed for x in v)
    x = tuple(u[i]*math.cos(theta) + q[i]*math.sin(theta) for i in range(3))
    return math.degrees(math.atan2(x[1], x[0])) % 360.0, math.degrees(math.atan2(x[2], math.hypot(x[0], x[1])))

def sep(ra1, dec1, ra2, dec2):
    a1,d1,a2,d2=map(math.radians,(ra1,dec1,ra2,dec2))
    h=math.sin((d2-d1)/2)**2+math.cos(d1)*math.cos(d2)*math.sin((a2-a1)/2)**2
    return math.degrees(2*math.asin(math.sqrt(min(1.0,max(0.0,h)))))*3600

def sigma_arcsec(args, target_epoch):
    if args.coord_epoch is None:
        return None
    dt=target_epoch-args.coord_epoch
    terms=[x*x for x in (args.ra_error_mas,args.dec_error_mas) if x is not None]
    terms += [(dt*x)**2 for x in (args.pmra_error_masyr,args.pmdec_error_masyr) if x is not None]
    return math.sqrt(sum(terms))/1000 if terms else None

def raw_save(outdir, source_id, name, body, ext):
    d=Path(outdir)/"raw"
    d.mkdir(parents=True,exist_ok=True)
    sid=re.sub(r"[^A-Za-z0-9_.-]","_",str(source_id))
    p=d/f"{sid}_{name}.{ext}"
    p.write_bytes(body)
    return str(p)

def parse_vizier(text):
    lines=text.splitlines()
    h=None
    for i,line in enumerate(lines):
        c=next(csv.reader([line],delimiter="\t"))
        if "_r" in c and "RAJ2000" in c:
            h=i; headers=c; break
    if h is None: return []
    out=[]
    for line in lines[h+1:]:
        if not line.strip(): continue
        c=next(csv.reader([line],delimiter="\t"))
        if c and (c[0]=="arcsec" or set(c[0]) <= {"-"}): continue
        c += [""]*max(0,len(headers)-len(c))
        r={headers[j]:c[j].strip() for j in range(len(headers))}
        if r.get("ID") or r.get("ASASSN-V") or r.get("Seq"): out.append(r)
    return out

def query_vizier(args,outdir,key,radius,center):
    cat,title=CATALOGS[key]
    params={"-source":cat,"-c":f"{center[0]:.10f} {center[1]:.10f}",
            "-c.rs":f"{radius:.4f}","-out.max":"100","-out.form":"TSV","-out.add":"_r"}
    meta={"catalog":cat,"title":title,"request_url":VIZIER+"?"+urlencode(params),
          "center_deg":list(center),"radius_arcsec":radius,"retrieved_utc":stamp()}
    try:
        r=S.get(VIZIER,params=params,timeout=45)
        meta.update(http_status=r.status_code,response_bytes=len(r.content))
        r.raise_for_status()
        path=raw_save(outdir,args.source_id,key,r.content,"tsv")
        meta.update(raw_response_path=path,sha256=hashlib.sha256(r.content).hexdigest())
        if "#Table" not in r.text or cat not in r.text: raise RuntimeError("Expected VizieR table metadata absent")
        rows=parse_vizier(r.text); matches=[]
        for row in rows:
            # All original catalogue fields, including identifiers, remain strings.
            item=dict(row)
            ra,dec=fnum(row.get("RAJ2000")),fnum(row.get("DEJ2000"))
            item["catalog_sep_arcsec_reported"]=fnum(row.get("_r"))
            item["input_position_sep_arcsec_recomputed"]=sep(args.ra,args.dec,ra,dec) if ra is not None and dec is not None else None
            item["period_days"]=row.get("Per")
            item["period_g_days"]=row.get("Per-g")
            item["period_r_days"]=row.get("Per-r")
            item["variability_type"]=row.get("Type")
            item["source_identifier"]=row.get("ID") or row.get("ASASSN-V") or row.get("Seq")
            matches.append(item)
        meta.update(status="records_found" if matches else "no_records_within_search_radius",
                    match_count=len(matches),matches=matches)
        meta["interpretation"]="No record returned in this cone is not evidence of non-variability." if not matches else "Candidate catalogue rows only; inspect epoch, separation, IDs, and crowding before associating."
    except Exception as e:
        meta.update(status="query_failed",error=f"{type(e).__name__}: {e}",matches=[],match_count=0)
    return meta

def query_asassn_old(args,outdir,radius):
    from bs4 import BeautifulSoup
    radmin=min(10.0,radius/60.0)
    params={"ra":f"{args.ra:.10f}","dec":f"{args.dec:.10f}","radius":f"{radmin:.4f}",
            "show_non_periodic":"on","show_without_class":"on"}
    meta={"catalog":"ASAS-SN Variable Stars Database legacy search","request_url":ASASSN_OLD+"?"+urlencode(params),
          "radius_arcsec":radius,"retrieved_utc":stamp()}
    try:
        r=S.get(ASASSN_OLD,params=params,timeout=45)
        meta.update(http_status=r.status_code,response_bytes=len(r.content));r.raise_for_status()
        meta["raw_response_path"]=raw_save(outdir,args.source_id,"asas_sn_legacy",r.content,"html")
        meta["sha256"]=hashlib.sha256(r.content).hexdigest()
        soup=BeautifulSoup(r.text,"html.parser")
        matches=[]
        for table in soup.select("table"):
            if "ASAS-SN Name" not in table.get_text(" ",strip=True): continue
            for tr in table.select("tr"):
                cells=[x.get_text(" ",strip=True) for x in tr.select("th,td")]
                if len(cells)>=9 and cells[0] not in {"ASAS-SN Name","No Variables found"}:
                    matches.append({"source_identifier":str(cells[0]),"other_names":cells[1],"ra":cells[2],"dec":cells[3],
                                    "separation_arcsec_reported":fnum(cells[4]),
                                    "input_position_sep_arcsec_recomputed":sep(args.ra,args.dec,fnum(cells[2]),fnum(cells[3])) if fnum(cells[2]) is not None and fnum(cells[3]) is not None else None,
                                    "mean_vmag":cells[5],"amplitude_mag":cells[6],
                                    "period_days":cells[7],"variability_type":cells[8]})
        total=re.search(r"Total Light Curves Found:\s*(\d+)",soup.get_text(" ",strip=True))
        meta.update(status="records_found" if matches else "no_records_within_search_radius",
                    match_count=len(matches),matches=matches,
                    site_reported_total_light_curves=int(total.group(1)) if total else None)
        if not matches: meta["interpretation"]="No record returned by this database query; not evidence of non-variability."
    except Exception as e:
        meta.update(status="query_failed",error=f"{type(e).__name__}: {e}",matches=[],match_count=0)
    return meta

def query_asassn_v3(args,outdir,radius,center):
    params={"ra":f"{center[0]:.10f}","dec":f"{center[1]:.10f}","r":f"{min(radius,60.0):.4f}","format":"json"}
    meta={"catalog":"ASAS-SN Sky Patrol V3 star-cone coverage","request_url":ASASSN_V3+"?"+urlencode(params),
          "center_deg":list(center),"radius_arcsec":min(radius,60.0),"retrieved_utc":stamp()}
    try:
        r=S.get(ASASSN_V3,params=params,timeout=45)
        meta.update(http_status=r.status_code,response_bytes=len(r.content));r.raise_for_status()
        meta["raw_response_path"]=raw_save(outdir,args.source_id,"asassn_v3_cone",r.content,"json")
        meta["sha256"]=hashlib.sha256(r.content).hexdigest()
        payload=r.json()
        rows=payload if isinstance(payload,list) else payload.get("rows",payload.get("stars",payload.get("results",payload.get("data",[])))) if isinstance(payload,dict) else []
        matches=[]
        for rec in rows or []:
            x=dict(rec) if isinstance(rec,dict) else {"raw_record":str(rec)}
            if x.get("star_id") is not None: x["star_id"]=str(x["star_id"])
            x["source_identifier"]=str(x.get("star_id") or x.get("id") or x.get("name") or "")
            x["separation_arcsec_reported"]=fnum(x.get("sep_arcsec") or x.get("dist") or x.get("distance"))
            x["input_position_sep_arcsec_recomputed"]=sep(args.ra,args.dec,fnum(x.get("ra")),fnum(x.get("dec"))) if fnum(x.get("ra")) is not None and fnum(x.get("dec")) is not None else None
            x["period_days"]=x.get("period")
            x["variability_type"]=x.get("type") or x.get("variable_type")
            matches.append(x)
        meta.update(status="records_found" if matches else "no_records_within_search_radius",
                    match_count=len(matches),matches=matches)
        if matches: meta["interpretation"]="Survey coverage/epoch counts do not by themselves establish variability subtype or period."
        else: meta["interpretation"]="No source returned in this cone; not evidence of non-variability."
    except Exception as e:
        meta.update(status="query_failed",error=f"{type(e).__name__}: {e}",matches=[],match_count=0)
    return meta

def query_mast(args,radius,outdir):
    meta={"catalog":"MAST TESS time-series products and Tesscut sector discovery",
          "astroquery_method":"Observations.query_criteria + Tesscut.get_sectors",
          "query_endpoint":"https://mast.stsci.edu/api/v0/invoke (MAST API, astroquery wrapper)",
          "criteria":{"ra_deg":args.ra,"dec_deg":args.dec,"radius_arcsec":radius,
                      "obs_collection":"TESS","dataproduct_type":"timeseries"},
          "no_science_files_downloaded":True,"retrieved_utc":stamp()}
    try:
        import astropy.units as u
        from astropy.coordinates import SkyCoord
        from astroquery.mast import Observations,Tesscut
        c=SkyCoord(ra=args.ra*u.deg,dec=args.dec*u.deg,frame="icrs")
        obs=Observations.query_criteria(coordinates=c,radius=radius*u.arcsec,
                                        obs_collection="TESS",dataproduct_type="timeseries")
        def val(v):
            try:
                if getattr(v,"mask",False): return None
            except Exception: pass
            if hasattr(v,"item"):
                try: v=v.item()
                except Exception: pass
            return str(v) if v is not None else None
        om=[]
        for row in obs:
            x={k:val(row[k]) for k in obs.colnames}
            for k in obs.colnames:
                if k.lower().endswith("id") and x.get(k) is not None:x[k]=str(x[k])
            x["input_position_sep_arcsec_recomputed"]=sep(args.ra,args.dec,fnum(x.get("s_ra")),fnum(x.get("s_dec"))) if fnum(x.get("s_ra")) is not None and fnum(x.get("s_dec")) is not None else None
            om.append(x)
        sec=Tesscut.get_sectors(coordinates=c)
        sm=[{k:val(row[k]) for k in sec.colnames} for row in sec]
        raw_json=json.dumps({"query_criteria":meta["criteria"],"timeseries_observations":om,"tesscut_sectors":sm},indent=2,ensure_ascii=False).encode("utf-8")
        meta["raw_response_path"]=raw_save(outdir,args.source_id,"mast_tess_queries",raw_json,"json")
        meta["sha256"]=hashlib.sha256(raw_json).hexdigest()
        meta["timeseries_observations"]={"status":"records_found" if om else "no_products_within_search_radius",
                                         "match_count":len(om),"matches":om}
        meta["tesscut_sectors"]={"status":"sectors_found" if sm else "no_sector_coverage",
                                 "match_count":len(sm),"matches":sm,
                                 "interpretation":"FFI coverage only, not a downloaded light curve."}
    except Exception as e:
        meta.update(status="query_failed",error=f"{type(e).__name__}: {e}")
    return meta

def run(a):
    outdir=Path(a.outdir);outdir.mkdir(parents=True,exist_ok=True)
    # ZTF 2019.0 is only an approximate observing-window proxy, not an asserted
    # per-row position epoch. ASAS-SN V3 documents its positions at epoch 2015.5.
    ztf=(a.ra,a.dec);v3=(a.ra,a.dec)
    if a.coord_epoch is not None and a.pmra is not None and a.pmdec is not None:
        ztf=propagate(a.ra,a.dec,a.pmra,a.pmdec,a.coord_epoch,2019.0)
        v3=propagate(a.ra,a.dec,a.pmra,a.pmdec,a.coord_epoch,2015.5)
    res={"schema_version":"1.0","created_utc":stamp(),"source_id":str(a.source_id),
         "input_position":{"ra_deg":a.ra,"dec_deg":a.dec,"coordinate_epoch_year":a.coord_epoch,
           "pmra_cosdec_masyr":a.pmra,"pmdec_masyr":a.pmdec,"ra_error_mas":a.ra_error_mas,
           "dec_error_mas":a.dec_error_mas,"pmra_error_masyr":a.pmra_error_masyr,
           "pmdec_error_masyr":a.pmdec_error_masyr,"identifier_type":"string"},
         "search_radius_arcsec":a.radius_arcsec,
         "uncertainty_diagnostic":{"ztf_2019_proxy_1sigma_arcsec":sigma_arcsec(a,2019.0),
           "asassn_v3_2015_5_1sigma_arcsec":sigma_arcsec(a,2015.5),
           "warning":"Approximate independent errors, no covariance; not a match probability."},
         "surveys":{},"limits":[
           "Non-detection is not evidence of non-variability; no automated identity decision.",
           "ZTF CPVS coordinates are queried near the input position; 2019.0 is only a cone-center proxy when proper motion is supplied.",
           "ASAS-SN Sky Patrol V3 positions use documented epoch 2015.5 when source epoch and proper motion are supplied.",
           "No ZVAR DR1 query: its official API requires credentials; https://api.zvar.caltech.edu/imdiff/docs and https://arxiv.org/html/2611.16166v1.",
           "No light-curve files downloaded. For selected survivors, use Sky Patrol V3 LC endpoint or Lightkurve search_tesscut on available sectors."
         ]}
    res["surveys"]["ztf_periodic"]=query_vizier(a,outdir,"ztf_periodic",a.radius_arcsec,ztf)
    res["surveys"]["ztf_suspected"]=query_vizier(a,outdir,"ztf_suspected",a.radius_arcsec,ztf)
    res["surveys"]["asas_sn_2021"]=query_vizier(a,outdir,"asas_sn_2021",a.radius_arcsec,(a.ra,a.dec))
    res["surveys"]["asas_sn_legacy_database"]=query_asassn_old(a,outdir,a.radius_arcsec)
    res["surveys"]["asas_sn_sky_patrol_v3"]=query_asassn_v3(a,outdir,a.radius_arcsec,v3)
    res["surveys"]["mast_tess"]=query_mast(a,a.radius_arcsec,outdir)
    sid=re.sub(r"[^A-Za-z0-9_.-]","_",str(a.source_id))
    outfile=outdir/f"photometry_{sid}.json"
    outfile.write_text(json.dumps(res,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    lines=[f"\n{stamp()} PHOTOMETRY helper read-only query batch; source_id={a.source_id} (string)."]
    for k,v in res["surveys"].items():
        if k=="mast_tess":
            status=f"time-series={v.get('timeseries_observations',{}).get('status','failed')}; TESSCut={v.get('tesscut_sectors',{}).get('status','failed')}"
            count=v.get("timeseries_observations",{}).get("match_count","n/a")
        else: status=v.get("status","unknown");count=v.get("match_count","n/a")
        lines.append(f"- {k}: {status}, matches={count}, query={v.get('request_url',v.get('criteria'))}, raw={v.get('raw_response_path','not saved')}"+(f", failure={v['error']}" if v.get("error") else ""))
    with open(a.log,"a",encoding="utf-8") as f:f.write("\n".join(lines)+"\n")
    print(json.dumps({"source_id":str(a.source_id),"output_json_path":str(outfile),
      "surveys":{k:{"status":v.get("status"),"match_count":v.get("match_count"),
         "timeseries":v.get("timeseries_observations",{}).get("status"),
         "tesscut":v.get("tesscut_sectors",{}).get("status"),"error":v.get("error")}
         for k,v in res["surveys"].items()}},indent=2))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-id",required=True,help="Identifier, retained as a string.")
    p.add_argument("--ra",required=True,type=float,help="ICRS RA degrees.")
    p.add_argument("--dec",required=True,type=float,help="ICRS Dec degrees.")
    p.add_argument("--coord-epoch",type=float,default=None)
    p.add_argument("--pmra",type=float,default=None,help="mu_alpha*cos(dec), mas/year.")
    p.add_argument("--pmdec",type=float,default=None,help="mu_delta, mas/year.")
    p.add_argument("--ra-error-mas",type=float,default=None)
    p.add_argument("--dec-error-mas",type=float,default=None)
    p.add_argument("--pmra-error-masyr",type=float,default=None)
    p.add_argument("--pmdec-error-masyr",type=float,default=None)
    p.add_argument("--radius-arcsec",type=float,default=5.0)
    p.add_argument("--outdir",default="results/photometry")
    p.add_argument("--log",default="LOG.md")
    a=p.parse_args()
    if not -360<=a.ra<=360 or not -90<=a.dec<=90:p.error("Coordinate out of range")
    if a.radius_arcsec<=0:p.error("Search radius must be positive")
    run(a)

if __name__=="__main__":main()
