import csv, json, re, statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path
root=Path(__file__).resolve().parent.parent
folder=root/'results/validation/challenge_load'; project='cloud-lab-challenge-validation-128-'
def memory(s):
 m=re.fullmatch(r'\s*([\d.]+)\s*([KMGT]?i?B)\s*',s,re.I)
 if not m: raise ValueError(f'Unknown unit {s}')
 factor={'b':1,'kb':1000,'mb':1000**2,'gb':1000**3,'tb':1000**4,'kib':1024,'mib':1024**2,'gib':1024**3,'tib':1024**4}[m[2].lower()]
 return float(m[1])*factor/(1024**2)
summary=[]; series=[]
for profile in ('steady','spike'):
 samples=defaultdict(dict); errors=[]
 for no,line in enumerate((folder/(profile+'.tsv')).read_text(encoding='utf-8-sig').splitlines(),1):
  try:
   ts,raw=line.split('\t',1); item=json.loads(raw); name=item['Name']
   if not name.startswith(project): continue
   if name in samples[ts]: raise ValueError('duplicate container')
   used=item['MemUsage'].split('/',1)[0]
   samples[ts][name]=(float(item['CPUPerc'].strip().rstrip('%')),memory(used))
  except (ValueError,KeyError,IndexError,json.JSONDecodeError) as e: errors.append(f'{no}: {e}')
 if errors: raise ValueError(f'{profile}: {errors}')
 ordered=sorted(samples.items()); complete=[(t,v) for t,v in ordered if len(v)==7 and sum('-backend-' in n for n in v)==6 and sum('-loadbalancer-' in n for n in v)==1]
 if not complete: raise ValueError(f'{profile}: no complete samples')
 start=datetime.fromisoformat(complete[0][0].replace('Z','+00:00'))
 cpus=[]; memories=[]
 for stamp,entries in complete:
  seconds=(datetime.fromisoformat(stamp.replace('Z','+00:00'))-start).total_seconds()
  cpu=sum(x[0] for x in entries.values()); mem=sum(x[1] for x in entries.values()); cpus.append(cpu); memories.append(mem)
  series.append({'profile':profile,'timestamp_utc':stamp,'seconds_from_first_sample':seconds,'containers':len(entries),'cpu_pct_sum':cpu,'memory_mib_sum':mem})
 summary.append({'profile':profile,'total_samples':len(ordered),'complete_samples':len(complete),'incomplete_samples':len(ordered)-len(complete),'first_sample_utc':complete[0][0],'last_sample_utc':complete[-1][0],'mean_cpu_pct_sum':statistics.mean(cpus),'peak_cpu_pct_sum':max(cpus),'mean_memory_mib_sum':statistics.mean(memories),'peak_memory_mib_sum':max(memories)})
for name,rows in [('resource_summary.csv',summary),('resource_timeseries.csv',series)]:
 with (folder/name).open('w',encoding='utf-8',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
print(json.dumps(summary,indent=2))
