"""Regenerate presentation SVG and PNG figures from the archived results."""
import json
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUNS = {"L40S · 16": "16-7389307", "A100 · 32": "32-7386301", "H100 · 32": "32-7386237"}
BLUE, TEAL, GRAY = "#235A86", "#10796D", "#697889"
plt.rcParams.update({"svg.hashsalt":"larb-bridge", "font.family":"DejaVu Sans",
                     "axes.spines.top":False, "axes.spines.right":False,
                     "axes.titleweight":"bold", "font.size":11})
runs = {label:json.loads((ROOT/"results"/run/"summaries.json").read_text())
        for label,run in RUNS.items()}


def save(fig, name):
    fig.tight_layout()
    fig.savefig(HERE/f"{name}.svg", metadata={"Date":None})
    svg = HERE/f"{name}.svg"
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines())+"\n")
    fig.savefig(HERE/f"{name}.png", dpi=180)
    plt.close(fig)


def arm(rows, name):
    return [r for r in rows if r["arm"]==name]


def pooled(rows, key):
    if key=="goodput":
        return 60*sum(r["correct_on_time"] for r in rows)/sum(r["observation_s"] for r in rows)
    if key=="tokens":
        return sum(r["total_output_tokens"] for r in rows)/1000
    return 100*sum(r["correct"] for r in rows)/sum(r["planned"] for r in rows)


def primary():
    fig,axes = plt.subplots(1,3,figsize=(12,4.5))
    labels = list(runs)
    for ax, (key,title,fmt) in zip(axes,[
        ("goodput","Correct on time / minute",".2f"), ("tokens","Output tokens (thousands)",".0f"),
        ("accuracy","Eventually correct (%)",".1f")]):
        for name,label,color,offset in (("arrival","Uniform-High + admission",BLUE,-.18),
                                        ("coin-arrival","Probabilistic + admission",TEAL,.18)):
            vals = [pooled(arm(rows,name),key) for rows in runs.values()]
            bars = ax.bar([i+offset for i in range(len(labels))],vals,width=.32,color=color,label=label)
            ax.bar_label(bars,labels=[format(v,fmt) for v in vals],padding=3,fontsize=9)
        ax.set_xticks(range(len(labels)),labels)
        ax.set_title(title)
        ax.set_ylim(0,ax.get_ylim()[1]*1.10)
    axes[1].legend(frameon=False,loc="upper center",bbox_to_anchor=(.5,-.12),ncol=2)
    fig.suptitle("Probabilistic admission saves tokens across all three configurations",fontweight="bold")
    save(fig,"bridge-primary")


def congestion():
    fig,axes = plt.subplots(1,2,figsize=(10.5,4.5))
    arms = ("fixed4k","fixed8k","arrival","coin-arrival")
    labels = ("Fixed 4K","Fixed 8K","Uniform + admission","Prob. + admission")
    for ax, (key,title) in zip(axes,[("mean_queue_s","Mean queue time (s)"),
                                    ("p95_latency_s","Block p95 end-to-end latency (s)")]):
        for gpu,color,offset in (("A100 · 32",BLUE,-.16),("H100 · 32",TEAL,.16)):
            vals = [[r[key] for r in arm(runs[gpu],name)] for name in arms]
            x = [i+offset for i in range(len(arms))]
            avg = [mean(v) for v in vals]
            if key=="mean_queue_s":
                ax.bar(x,avg,width=.28,color=color,label=gpu)
                ax.bar_label(ax.containers[-1],labels=[f"{v:.1f}" for v in avg],padding=2,fontsize=9)
            else:
                for i, (pos,values) in enumerate(zip(x,vals)):
                    ax.plot([pos]*len(values),values,"o-",color=color,label=gpu if not i else None)
        ax.set_xticks(range(len(arms)),labels,rotation=18,ha="right")
        ax.set_title(title)
        ax.set_ylim(bottom=0)
    axes[1].legend(frameon=False,loc="upper right")
    fig.suptitle("A100 and H100 replayed the same 32-slot traces",fontweight="bold")
    save(fig,"a100-h100-congestion")


def offline():
    root = ROOT.parent/"adaptive-reasoning/results/closeout/evidence.json"
    data = json.loads(root.read_text())["offline"]["coin_offline"]
    fig,ax = plt.subplots(figsize=(8,4.6))
    for key,label,color,offset in (
        ("fixed_medium","Fixed Medium",GRAY,(8,3)),
        ("fixed_high","Fixed High",GRAY,(-84,8)),
        ("global_expected","Global coin",TEAL,(-48,-21)),
        ("within_source_shuffle","Within-source shuffle",GRAY,(8,10)),
        ("learned","Learned routing",BLUE,(8,-2)),
    ):
        row = data[key]
        tokens = row["tokens"]+(data["router_prefill_tokens"] if key=="learned" else 0)
        accuracy = 100*row["accuracy"]
        ax.scatter(tokens,accuracy,color=color,s=64)
        ax.annotate(label,(tokens,accuracy),xytext=offset,textcoords="offset points")
    ax.set(xlabel="Mean charged tokens per request",ylabel="Accuracy (%)",xlim=(1550,4150),ylim=(70,84),
           title="Offline reasoning allocation · 96 held-out mixed questions")
    save(fig,"learned-vs-randomized")


if __name__=="__main__":
    primary()
    congestion()
    offline()
