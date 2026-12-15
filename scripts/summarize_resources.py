"""Summarize complete docker-stats samples; never use incomplete snapshots in averages."""
import argparse, csv, json, re, statistics, sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
root=Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser()
parser.add_argument('--require-complete',action='store_true',help='Return nonzero if any required run is missing or incomplete')
parser.add_argument('--validation',action='store_true',help='Analyze short runner validation')
parser.add_argument('--challenge-validation',action='store_true',help='Analyze one-run challenge validation')
args=parser.parse_args()
if args.validation and args.challenge_validation: parser.error('Choose one validation mode')
if args.challenge_validation:
 source=root/'results/validation/challenge_load'; output=root/'results/validation/challenge_resource_analysis'; project='cloud-lab-challenge-validation-128-'; expected={'steady':6,'spike':6}
elif args.validation:
 source=root/'results/validation/resources'; output=root/'results/validation'; project='cloud-lab-validation-128-'; expected={f'{s}1':n for s,n in [('A',1),('B',2),('C',6)]}
else:
 source=root/'results/resource_monitoring'; output=root/'results/processed'; project='cloud-lab-128-'; expected={**{f'{s}{i}':n for s,n in [('A',1),('B',2),('C',6)] for i in range(1,4)},**{f'{s}_{i}':6 for s in ('steady','spike') for i in range(1,4)}}
output.mkdir(parents=True,exist_ok=True)
def memory(s):
 m=re.fullmatch(r'\s*([\d.]+)\s*([KMGT]?i?B)\s*',s,re.I)
 if not m: raise ValueError(f'Unrecognized memory unit: {s}')
 units={'b':1,'kb':1000,'mb':1000**2,'gb':1000**3,'tb':1000**4,'kib':1024,'mib':1024**2,'gib':1024**3,'tib':1024**4}
 return float(m[1])*units[m[2].lower()]/1024**2

def write(path,rows,columns):
 with path.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows(rows)
summary=[]; timeseries=[]; quality=[]
for run,backends in expected.items():
 path=source/(run+'.tsv'); samples=defaultdict(dict); errors=[]
 if not path.exists():
  quality.append({'run':run,'status':'MISSING','total_samples':0,'complete_samples':0,'incomplete_samples':0,'errors':0});continue
 for no,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
  try:
   ts,payload=line.split('\t',1); datetime.fromisoformat(ts.replace('Z','+00:00')); x=json.loads(payload); name=x['Name']
   if not name.startswith(project): continue
   if name in samples[ts]: raise ValueError('duplicate container in sample')
   used,limit=x['MemUsage'].split('/',1)
   samples[ts][name]=(float(x['CPUPerc'].strip().rstrip('%')),memory(used),memory(limit))
  except (ValueError,KeyError,IndexError,json.JSONDecodeError) as e: errors.append(f'line {no}: {e}')
 ordered=sorted(samples.items()); complete=[(t,v) for t,v in ordered if len(v)==backends+1 and sum('-backend-' in n for n in v)==backends and sum('-loadbalancer-' in n for n in v)==1]
 status='ERROR' if errors else 'INCOMPLETE' if len(complete)!=len(ordered) else 'OK' if complete else 'EMPTY'
 quality.append({'run':run,'status':status,'total_samples':len(ordered),'complete_samples':len(complete),'incomplete_samples':len(ordered)-len(complete),'errors':len(errors)})
 for error in errors: print(f'{run} {error}')
 if not complete or errors: continue
 start=datetime.fromisoformat(complete[0][0].replace('Z','+00:00')); cpus=[];mems=[]
 for stamp,entries in complete:
  cpu=sum(v[0] for v in entries.values());mem=sum(v[1] for v in entries.values());cpus.append(cpu);mems.append(mem)
  timeseries.append({'run':run,'timestamp_utc':stamp,'seconds_from_first_sample':(datetime.fromisoformat(stamp.replace('Z','+00:00'))-start).total_seconds(),'container_count':len(entries),'cpu_pct_sum':cpu,'memory_mib_sum':mem})
 summary.append({'run':run,'replicas':backends,'total_samples':len(ordered),'complete_samples':len(complete),'incomplete_samples':len(ordered)-len(complete),'first_sample_utc':complete[0][0],'last_sample_utc':complete[-1][0],'mean_cpu_pct_sum':statistics.mean(cpus),'peak_cpu_pct_sum':max(cpus),'mean_memory_mib_sum':statistics.mean(mems),'peak_memory_mib_sum':max(mems)})
write(output/'resource_quality.csv',quality,['run','status','total_samples','complete_samples','incomplete_samples','errors'])
write(output/'resource_summary.csv',summary,['run','replicas','total_samples','complete_samples','incomplete_samples','first_sample_utc','last_sample_utc','mean_cpu_pct_sum','peak_cpu_pct_sum','mean_memory_mib_sum','peak_memory_mib_sum'])
write(output/'resource_timeseries.csv',timeseries,['run','timestamp_utc','seconds_from_first_sample','container_count','cpu_pct_sum','memory_mib_sum'])
medians=[]
if not args.validation and not args.challenge_validation:
 for group,names in [(s,[f'{s}{i}' for i in range(1,4)]) for s in ('A','B','C')]+[(s,[f'{s}_{i}' for i in range(1,4)]) for s in ('steady','spike')]:
  items=[r for r in summary if r['run'] in names]
  if len(items)==3 and all(next(q for q in quality if q['run']==r['run'])['status']=='OK' for r in items):
   medians.append({'scenario':group,**{k:statistics.median(r[k] for r in items) for k in ('mean_cpu_pct_sum','peak_cpu_pct_sum','mean_memory_mib_sum','peak_memory_mib_sum')}})
 write(output/'resource_medians.csv',medians,['scenario','mean_cpu_pct_sum','peak_cpu_pct_sum','mean_memory_mib_sum','peak_memory_mib_sum'])
print(f'Analyzed {len(summary)}/{len(expected)} runs; quality: {output / "resource_quality.csv"}')

if args.require_complete and any(q['status'] != 'OK' for q in quality): sys.exit(1)
