"""Read-only, sequential, audited TAP queries. No epoch download support."""
import datetime, hashlib, json, pathlib, requests, sys, time
ROOT=pathlib.Path(__file__).resolve().parent
ENDPOINT='https://gaia.ari.uni-heidelberg.de/tap/sync'
def log(text):
 with (ROOT/'LOG.md').open('a') as f:f.write('\n'+datetime.datetime.now(datetime.timezone.utc).isoformat()+' '+text+'\n')
def query(label, adql, maxrec=2000000):
 (ROOT/'queries'/f'{label}.adql').write_text(adql)
 log(f'Query {label}\n```sql\n{adql}\n```\nEndpoint {ENDPOINT}, MAXREC {maxrec}.')
 start=time.monotonic()
 try:
  r=requests.get(ENDPOINT,params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','MAXREC':maxrec,'QUERY':adql},timeout=180)
  (ROOT/'raw'/f'{label}.csv').write_bytes(r.content)
  meta={'status':r.status_code,'seconds':time.monotonic()-start,'bytes':len(r.content),'sha256':hashlib.sha256(r.content).hexdigest(),'url':r.url,'headers':dict(r.headers)}
  (ROOT/'raw'/f'{label}.json').write_text(json.dumps(meta,indent=2))
  log(f'Query {label} response {meta}. All bytes preserved; status alone is not proof of complete rows.')
  r.raise_for_status()
  if 'QUERY_STATUS' in r.text and ('ERROR' in r.text or 'OVERFLOW' in r.text):raise RuntimeError('TAP query error or overflow')
  return r.text
 except Exception as e:log(f'Query {label} failed {e!r}');raise
if __name__=='__main__':print(query(sys.argv[1],pathlib.Path(sys.argv[2]).read_text()))
