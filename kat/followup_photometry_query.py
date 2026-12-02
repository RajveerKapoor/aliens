import requests,concurrent.futures,json,pathlib,datetime
root=pathlib.Path('/home/kit/gaia-bh/followup_photometry');root.mkdir(exist_ok=True)
targets={'514726752123834240':(34.420579560063615,63.43106796505823),'510201815097658368':(21.52168315215007,60.20199111672333)}
cats={'2mass':('II/246/out',15),'allwise':('II/328/allwise',15),'galex':('II/335/galex_ais',20),'galex_mis':('II/312/mis',20)}
def do(job):
 sid,name,base,params=job
 try:
  r=requests.get(base,params=params,timeout=55); path=root/(sid+'_'+name+'.tsv');path.write_bytes(r.content)
  return {'id':sid,'name':name,'url':r.url,'status':r.status_code,'bytes':len(r.content),'path':str(path),'preview_tail':r.text[-1200:]}
 except Exception as e: return {'id':sid,'name':name,'error':str(e)}
jobs=[]
for sid,(ra,dec) in targets.items():
 for name,(cat,radius) in cats.items():
  jobs.append((sid,name,'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',{'-source':cat,'-c':f'{ra:.12f} {dec:+.12f}','-c.rs':radius,'-out.all':'1','-out.add':'_r','-sort':'_r','-out.max':'100'}))
 jobs.append((sid,'simbad','https://simbad.cfa.harvard.edu/simbad/sim-coo',{'Coord':f'{ra:.12f} {dec:+.12f}','Radius':'20','Radius.unit':'arcsec','output.format':'TSV','output.max':'100'}))
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: res=list(ex.map(do,jobs))
(root/'manifest.json').write_text(json.dumps(res,indent=2))
for x in res: print(json.dumps(x))
