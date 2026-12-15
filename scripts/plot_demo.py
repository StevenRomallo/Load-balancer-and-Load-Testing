import csv, statistics, sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'tools/python-deps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
rows=list(csv.DictReader((root/'results/demo_alternative/summary.csv').open(encoding='utf-8')))
fig,axes=plt.subplots(1,2,figsize=(8,3.4))
for ax,key,title in [(axes[0],'requests_per_s','Throughput (req/s)'),(axes[1],'p95_ms','P95 latency (ms)')]:
 vals=[statistics.median(float(r[key]) for r in rows if r['run'].startswith(s)) for s in ('A','B')]
 bars=ax.bar(['1 replica','4 replica'],vals,color=['#777777','#aaaaaa'])
 ax.set_title(title); ax.bar_label(bars,fmt='%.2f',padding=3); ax.set_ylim(0,max(vals)*1.25); ax.grid(axis='y',alpha=.25); ax.set_axisbelow(True)
fig.suptitle('Median demo alternatif — bukan benchmark final');fig.tight_layout()
(root/'graphs').mkdir(exist_ok=True)
fig.savefig(root/'graphs/demo_alternatif.png',dpi=180);plt.close(fig)
