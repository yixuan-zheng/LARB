"""Render a comparison figure from one allocation's incrementally saved results."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(sys.argv[1])
rows = json.loads((root/"summaries.json").read_text())
blocks = sorted({r["block"] for r in rows})
fig, axes = plt.subplots(1,len(blocks), figsize=(6*len(blocks),4), squeeze=False)
for ax, block in zip(axes[0],blocks):
    subset = [r for r in rows if r["block"] == block]
    labels = [r["arm"] for r in subset]
    x = range(len(labels))
    ax.bar(x,[100*r["good_rate"] for r in subset],color="#28798B",label="Correct on time")
    ax.scatter(x,[100*r["accuracy"] for r in subset],color="#1B2432",label="Eventually correct",zorder=3)
    ax.set_xticks(list(x),labels,rotation=35,ha="right")
    ax.set_ylim(0,100)
    ax.set_ylabel("Scored requests (%)")
    ax.set_title(f'{block} · {subset[0]["slots"]} slots · coin seed {subset[0]["coin_seed"]}')
    ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(root/"bridge-comparison.svg",metadata={"Date":None})
svg = root/"bridge-comparison.svg"
svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines())+"\n")
