#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "pandas", "seaborn"]
# ///
"""Electricity demand per person, China against the EU-27, with the world for scale.
Input: data-refresh/percapita-cn-eu.csv from `mill Refresh.scala chapter28bPerCapita`.
Usage: python percapita_cn_eu.py <csv> <out.svg>"""
import sys, pandas as pd, seaborn as sns, matplotlib.pyplot as plt

CN, EU, MUTED, TEXT = "#eb6834", "#2a78d6", "#8a8a85", "#161d1b"
STYLE = {"China": (CN, 2.4, "China"), "European Union (27)": (EU, 2.4, "EU-27"), "World": (MUTED, 1.4, "World")}

d = pd.read_csv(sys.argv[1])
s = {e: g.set_index("year").kwhd for e, g in d.groupby("entity")}
cn, eu = s["China"], s["European Union (27)"]
cross = next(y for y in cn.index if y in eu.index and cn[y] > eu[y])
last = int(cn.index.max())

sns.set_theme(style="whitegrid", rc={"grid.color": "#ededea", "axes.edgecolor": "#c9c9c4"})
fig, ax = plt.subplots(figsize=(8.4, 4.8))
for e, (c, lw, label) in STYLE.items():
    v = s[e]
    ax.plot(v.index, v.values, color=c, lw=lw, zorder=3 if c != MUTED else 2)
    ax.scatter([last], [v[last]], color=c, s=26, zorder=4)
    ax.text(last + 0.4, v[last], f"{label}  {v[last]:.1f}", color=c, va="center", fontsize=9.5,
            fontweight="bold" if c != MUTED else "normal")

ax.scatter([cross], [cn[cross]], s=90, facecolor="none", edgecolor=TEXT, lw=1, zorder=5)
ax.annotate(f"{cross}: China passes\nthe EU per person", (cross, cn[cross]), xytext=(cross - 9, cn[cross] + 3.2),
            fontsize=9, color=TEXT, arrowprops={"arrowstyle": "-", "color": MUTED, "lw": 0.8})
ax.text(2008, eu[2008] + 0.8, f"2008: {eu[2008]:.1f}", fontsize=8.5, color=EU, ha="center")

ax.set_xlim(2000, last + 4.2)
ax.set_xticks(range(2000, last + 1, 5))
ax.set_ylim(0, 24)
ax.set_ylabel("kWh per person per day", fontsize=10)
ax.grid(axis="x", visible=False)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fig.suptitle("Electricity per person: China has passed the EU", x=0.08, ha="left", fontsize=12.5,
             fontweight="bold", y=0.99)
fig.text(0.08, -0.02, "Electricity demand (generation plus net imports, losses included) divided by population.\n"
         "Data: Ember via Our World in Data, CC BY.", fontsize=9, color=MUTED, ha="left", va="top")
fig.savefig(sys.argv[2], format="svg", bbox_inches="tight", metadata={"Date": None})
print("wrote", sys.argv[2])
