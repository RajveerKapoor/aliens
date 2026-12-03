import requests,concurrent.futures,json,pathlib
p=pathlib.Path('/home/kit/gaia-bh/followup_photometry')
t={'514726752123834240':(34.420579560063615,63.43106796505823),'510201815097658368':(21.52168315215007,60.20199111672333)}
jobs=[]
for sid,(ra,dec) in t.items():
 q=f"SELECT basic.oid,basic.main_id,ref.bibcode,ref.title,ref.doi,has_ref.ref_raw_id FROM basic JOIN has_ref ON basic.oid=has_ref.oidref JOIN ref ON has_ref.oidbibref=ref.oidbib WHERE 1=CONTAINS(POINT('ICRS',basic.ra,basic.dec),CIRCLE('ICRS',{ra},{dec},0.00555555556))"
 jobs.append((sid,'simbad_refs_fixed','https://simbad.cfa.harvard.edu/simbad/sim-tap/sync',{'request':'doQuery','lang':'adql','format':'csv','query':q}))
 for name,cat,radius in [('gaiadr3','I/355/gaiadr3',5),('dr3_nss','I/357',5),('galex_field','II/335/table4',2100)]:
  jobs.append((sid,name,'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',{'-source':cat,'-c':f'{ra:.12f} {dec:+.12f}','-c.rs':radius,'-out.all':'1','-out.add':'_r','-sort':'_r','-out.max':'100'}))
def get(job):
 sid,name,base,params=job
 try:
  r=requests.get(base,params=params,timeout=65)
  (p/(sid+'_'+name+('.csv' if 'simbad' in name else '.tsv'))).write_bytes(r.content)
  return {'id':sid,'name':name,'url':r.url,'status':r.status_code,'bytes':len(r.content),'tail':r.text[-4000:]}
 except Exception as e:return {'id':sid,'name':name,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:res=list(ex.map(get,jobs))
(p/'extra_manifest.json').write_text(json.dumps(res,indent=2))
for row in res: print(json.dumps(row))
