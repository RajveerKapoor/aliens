import requests,json,pathlib,concurrent.futures
root=pathlib.Path('/home/kit/gaia-bh/followup_photometry')
targets={'514726752123834240':(34.420579560063615,63.43106796505823),'510201815097658368':(21.52168315215007,60.20199111672333)}
base='https://simbad.cfa.harvard.edu/simbad/sim-tap/sync'
qs={}
for s,(ra,dec) in targets.items():
 qs[s+'_simbad_cone_tap']=f"SELECT TOP 100 oid,main_id,otype,ra,dec,nbref,coo_bibcode FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.00555555556))"
 qs[s+'_simbad_aliases']=f"SELECT basic.oid,basic.main_id,basic.ra,basic.dec,ident.id FROM basic JOIN ident ON basic.oid=ident.oidref WHERE 1=CONTAINS(POINT('ICRS',basic.ra,basic.dec),CIRCLE('ICRS',{ra},{dec},0.00555555556))"
 qs[s+'_simbad_refs']=f"SELECT basic.oid,basic.main_id,basic.ra,basic.dec,ref.bibcode,ref.title FROM basic JOIN has_ref ON basic.oid=has_ref.oidref JOIN ref ON has_ref.bibcode=ref.bibcode WHERE 1=CONTAINS(POINT('ICRS',basic.ra,basic.dec),CIRCLE('ICRS',{ra},{dec},0.00555555556))"
def get(item):
 name,q=item
 try:
  r=requests.get(base,params={'request':'doQuery','lang':'adql','format':'csv','query':q},timeout=50)
  (root/(name+'.csv')).write_text(r.text)
  return {'name':name,'url':r.url,'status':r.status_code,'response':r.text}
 except Exception as e:return {'name':name,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as x:r=list(x.map(get,qs.items()))
(root/'simbad_tap_manifest.json').write_text(json.dumps(r,indent=2))
for row in r: print(json.dumps(row))
