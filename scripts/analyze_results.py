"""Read k6 summary exports. Never invent values or overwrite raw files."""
import csv, json, statistics, sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'tools/python-deps'))
out=root/'results/processed'; out.mkdir(parents=True,exist_ok=True)

def metric(metrics, name, key):
    item=metrics[name]; values=item.get('values', item)
    return float(values['value'] if key == 'rate' and key not in values and 'value' in values else values[key])

def read(path):
    d=json.loads(path.read_text(encoding='utf-8-sig')); m=d['metrics']
    return {'run':path.stem,'requests':metric(m,'http_reqs','count'), 'throughput':metric(m,'http_reqs','rate'), 'avg_ms':metric(m,'http_req_duration','avg'), 'p95_ms':metric(m,'http_req_duration','p(95)'), 'failed_pct':100*metric(m,'http_req_failed','rate'), 'checks_rate':metric(m,'checks','rate'), 'max_vus':metric(m,'vus_max','max')}

def write(name,rows):
    if not rows: return
    with (out/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

def group(kind,names):
    rows=[]; errors=[]
    for name in names:
        f=root/'results'/kind/(name+'.json')
        if not f.exists(): errors.append(f'{name}: missing'); continue
        try: rows.append(read(f))
        except (ValueError,KeyError,TypeError,json.JSONDecodeError) as e: errors.append(f'{name}: {e}')
    return rows,errors

bench,be=group('benchmark',[f'{x}{i}' for x in 'ABC' for i in range(1,4)])
challenge,ce=group('challenge',[f'{x}_{i}' for x in ('steady','spike') for i in range(1,4)])
write('benchmark_all_runs.csv',bench); write('challenge_all_runs.csv',challenge)
keys=('throughput','avg_ms','p95_ms','failed_pct')
def medians(rows,groups):
    result=[]
    for label,names in groups:
        subset=[r for r in rows if r['run'] in names]
        if len(subset)==3: result.append({'scenario':label,**{k:statistics.median(r[k] for r in subset) for k in keys}})
    return result
bm=medians(bench,[(x,[f'{x}{i}' for i in range(1,4)]) for x in 'ABC'])
cm=medians(challenge,[(x,[f'{x}_{i}' for i in range(1,4)]) for x in ('steady','spike')])
write('benchmark_median.csv',bm); write('challenge_median.csv',cm)
if len(bm)==3:
    base=bm[0]; comparisons=[]
    for row,n in zip(bm,(1,2,6)):
        speed=row['throughput']/base['throughput'] if base['throughput'] else None
        comparisons.append({'scenario':row['scenario'],'replicas':n,'throughput_improvement_pct':100*(speed-1) if speed is not None else None,'p95_reduction_pct':100*(base['p95_ms']-row['p95_ms'])/base['p95_ms'] if base['p95_ms'] else None,'speedup':speed,'scaling_efficiency_pct':100*speed/n if speed is not None else None})
    write('performance_comparison.csv',comparisons)
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        graph=root/'graphs'; graph.mkdir(exist_ok=True)
        for key,label in [('throughput','Throughput (requests/s)'),('p95_ms','P95 latency (ms)')]:
            fig,ax=plt.subplots(); ax.bar(['1','2','6'],[r[key] for r in bm],color='#777777'); ax.set_xlabel('Backend replicas'); ax.set_ylabel(label); fig.tight_layout(); fig.savefig(graph/(key+'.png'),dpi=180); plt.close(fig)
    except ImportError: print('matplotlib unavailable; benchmark graphs not generated',file=sys.stderr)
if len(cm)==2:
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig,axes=plt.subplots(1,2,figsize=(8,3.5))
        for ax,key,label in zip(axes,('throughput','p95_ms'),('Requests/s','P95 latency (ms)')):
            ax.bar(['steady','spike'],[r[key] for r in cm],color='#777777'); ax.set_ylabel(label)
        fig.tight_layout(); fig.savefig(root/'graphs/challenge.png',dpi=180); plt.close(fig)
    except ImportError: print('matplotlib unavailable; challenge graph not generated',file=sys.stderr)
summary={'valid_benchmark_runs':len(bench),'valid_challenge_runs':len(challenge),'missing_or_invalid':be+ce,'benchmark_medians':bm,'challenge_medians':cm}
(out/'analysis_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
