import requests,json,datetime,pathlib
base='https://gaia.ari.uni-heidelberg.de/tap/sync'
queries={
 'supp_metadata': "SELECT column_name,datatype,unit,description,ucd FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.nss_two_body_orbit_supp' ORDER BY column_index",
 'orbit_metadata': "SELECT column_name,datatype,unit,description,ucd FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.nss_two_body_orbit' ORDER BY column_index",
 'orbit_sample': 'SELECT TOP 1 * FROM gaiadr4.nss_two_body_orbit'
}
out={}
for k,q in queries.items():
 try:
  r=requests.get(base,params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q},timeout=40)
  out[k]={'url':r.url,'status':r.status_code,'body':r.text,'content_type':r.headers.get('Content-Type')}
 except Exception as e: out[k]={'exception':repr(e)}
 print(k,out[k].get('status'),len(out[k].get('body','')),out[k].get('exception',''))
pathlib.Path('/home/kit/gaia-bh/ari-browser-task.json').write_text(json.dumps(out,indent=2))
with open('/home/kit/gaia-bh/LOG.md','a') as f:
 f.write('\n2026-12-02 browser subtask: ARI TAP bounded metadata + TOP 1 checks, raw results in ari-browser-task.json. '+str({k:(v.get('status'),len(v.get('body','')),v.get('exception')) for k,v in out.items()})+'\n')
