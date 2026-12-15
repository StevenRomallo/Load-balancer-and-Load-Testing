import csv, json, statistics
from pathlib import Path
root=Path(__file__).resolve().parent.parent
folder=root/'results/demo_alternative'
rows=[]
for scenario in ('A','B'):
 for i in range(1,4):
  path=folder/f'demo_{scenario}{i}.json'
  if not path.exists(): raise SystemExit(f'Missing {path}')
  m=json.loads(path.read_text(encoding='utf-8-sig'))['metrics']
  def values(name):
   item=m[name]; return item.get('values',item)
  req=values('http_reqs'); latency=values('http_req_duration'); fail=values('http_req_failed'); checks=values('checks')
  rows.append({'run':f'{scenario}{i}','replicas':1 if scenario=='A' else 4,'requests':req['count'],'requests_per_s':req['rate'],'avg_ms':latency['avg'],'p95_ms':latency['p(95)'],'failed_percent':100*fail.get('rate',fail.get('value')),'checks_rate':checks.get('rate',checks.get('value'))})
with (folder/'summary.csv').open('w',newline='',encoding='utf-8') as f:
 writer=csv.DictWriter(f,fieldnames=rows[0]); writer.writeheader(); writer.writerows(rows)
for scenario in ('A','B'):
 r=[v for v in rows if v['run'].startswith(scenario)]
 print(scenario, 'median req/s',round(statistics.median(v['requests_per_s'] for v in r),2),'median P95 ms',round(statistics.median(v['p95_ms'] for v in r),2))
