#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "pandas", "seaborn"]
# ///
"""China's net additions of generating capacity each year, by source.
Input: data-refresh/cn-additions.csv from `mill Refresh.scala chapter28bChinaAdditions`.
Usage: python cn_additions.py <csv> <out.svg>"""
import sys, pandas as pd, seaborn as sns, matplotlib.pyplot as plt

COLOURS = {"Solar": "#e1a731", "Wind": "#1a7f6b", "Hydro": "#2e86c1", "Nuclear": "#8e44ad",
           "Bioenergy": "#8a6d3b", "Coal": "#333333", "Gas and other fossil": "#c0392b"}
MUTED, TEXT = "#8a8a85", "#161d1b"

d = pd.read_csv(sys.argv[1]).pivot(index="year", columns="group", values="gw")[list(COLOURS)]
last = int(d.index.max())

sns.set_theme(style="whitegrid", rc={"grid.color": "#ededea", "axes.edgecolor": "#c9c9c4"})
fig, ax = plt.subplots(figsize=(8.8, 5.0))
pos = d.clip(lower=0).cumsum(axis=1).shift(axis=1, fill_value=0)
neg = d.clip(upper=0).cumsum(axis=1).shift(axis=1, fill_value=0)
for g, c in COLOURS.items():
    v = d[g]
    bottom = pos[g].where(v >= 0, neg[g])
    ax.bar(d.index, v, bottom=bottom, color=c, width=0.7, label=g, zorder=2)

tot = d.sum(axis=1)
for y, t in tot.items():
    ax.text(y, d.clip(lower=0).sum(axis=1)[y] + 8, f"{t:.0f}", ha="center", va="bottom", fontsize=8.5, color=TEXT)

r = d.loc[last]
ax.annotate(f"{last}: solar {r['Solar']:.0f}, wind {r['Wind']:.0f},\ncoal and gas {r['Coal'] + r['Gas and other fossil']:.0f} GW",
            (last, d.clip(lower=0).sum(axis=1)[last] + 40), xytext=(last - 6.2, 520),
            fontsize=9, color=TEXT, arrowprops={"arrowstyle": "-", "color": MUTED, "lw": 0.8})

ax.set_xticks(d.index)
ax.set_ylim(min(0, d.clip(upper=0).sum(axis=1).min() * 1.3), 620)
ax.axhline(0, color="#c9c9c4", lw=0.8, zorder=1)
ax.set_ylabel("GW added in the year, net of closures", fontsize=10)
ax.grid(axis="x", visible=False)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
ax.legend(loc="upper left", frameon=False, fontsize=8.5, ncol=2)
fig.suptitle("What China adds to its power system each year", x=0.07, ha="left", fontsize=12.5,
             fontweight="bold", y=0.99)
fig.text(0.07, -0.02, "Change in installed capacity from the year before, so closures are already subtracted. Numbers above the bars\n"
         "are the year's net total. Data: Ember, yearly electricity data, CC BY.", fontsize=8.5, color=MUTED, ha="left", va="top")
fig.savefig(sys.argv[2], format="svg", bbox_inches="tight", metadata={"Date": None})
print("wrote", sys.argv[2])
