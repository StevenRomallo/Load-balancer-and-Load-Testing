import csv, sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/"tools/python-deps"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
rows=list(csv.DictReader((root/"results/validation/challenge_resource_analysis/resource_timeseries.csv").open(encoding="utf-8")))
fig,axes=plt.subplots(1,2,figsize=(8,3.5))
for profile in ("steady","spike"):
 data=[r for r in rows if r["run"]==profile]
 for ax,key in zip(axes,("cpu_pct_sum","memory_mib_sum")):
  ax.plot([float(r["seconds_from_first_sample"]) for r in data],[float(r[key]) for r in data],marker="o",markersize=3,label=profile)
for ax,y in zip(axes,("Total CPU container (%)","Total memori container (MiB)")):
 ax.set_xlabel("Detik sejak sampel pertama");ax.set_ylabel(y);ax.grid(alpha=.25);ax.legend()
fig.suptitle("Validasi sementara — satu run per profil");fig.tight_layout();fig.savefig(root/"graphs/challenge_validation_resources.png",dpi=180);plt.close(fig)
