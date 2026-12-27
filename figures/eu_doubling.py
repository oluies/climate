#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "pandas", "seaborn"]
# ///
"""EU-27 electricity demand since 1990, against a flat, doubled and tripled path to 2050.
Input: data-refresh/eu-doubling.csv from `mill Refresh.scala chapter28bEuDoubling`.
Usage: python eu_doubling.py <csv> <out.svg>"""
import sys, pandas as pd, seaborn as sns, matplotlib.pyplot as plt

EU, DOUBLE, TRIPLE, MUTED, TEXT = "#2a78d6", "#eb6834", "#c0392b", "#8a8a85", "#161d1b"

d = pd.read_csv(sys.argv[1])
s = {k: g.set_index("year").twh for k, g in d.groupby("series")}
h = s["history"]
y0, end = int(h.index.max()), int(s["double"].index.max())

def rate(path): return (path[end] / path[y0]) ** (1 / (end - y0)) - 1

sns.set_theme(style="whitegrid", rc={"grid.color": "#ededea", "axes.edgecolor": "#c9c9c4"})
fig, ax = plt.subplots(figsize=(8.8, 5.0))
ax.plot(h.index, h.values, color=EU, lw=2.6, zorder=3)
ax.scatter([y0], [h[y0]], color=EU, s=30, zorder=4)
ax.text(y0 - 0.5, h[y0] - 420, f"{y0}: {h[y0]:,.0f}".replace(",", " "), color=EU, ha="center", va="top",
        fontsize=9, fontweight="bold")

for key, c, ls, label in (("triple", TRIPLE, (0, (2, 2)), "tripled"), ("double", DOUBLE, (0, (5, 2)), "doubled"),
                          ("flat", MUTED, (0, (1, 2)), "flat")):
    v = s[key]
    ax.plot(v.index, v.values, color=c, lw=2.0, ls=ls, zorder=2)
    extra = "" if key == "flat" else f", {rate(v) * 100:.1f}% a year"
    ax.text(end + 0.6, v[end], f"{label}  {v[end]:,.0f}".replace(",", " ") + extra, color=c, va="center",
            fontsize=9, fontweight="bold" if key == "double" else "normal")

ax.axvspan(y0, end, color="#f3f3f0", zorder=0)
ax.text((y0 + end) / 2, 8900, f"to {end}", ha="center", fontsize=9, color=MUTED)
ax.set_xlim(1990, end + 0.5)
ax.set_ylim(0, 9300)
ax.set_xticks(range(1990, end + 1, 10))
ax.set_ylabel("TWh a year", fontsize=10)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}".replace(",", " "))
ax.grid(axis="x", visible=False)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fig.suptitle("EU electricity demand, and what a doubling asks", x=0.07, ha="left", fontsize=12.5,
             fontweight="bold", y=0.99)
fig.text(0.07, -0.02, "EU-27 demand: generation plus net imports, losses included. Paths from the last year to "
         f"{end} at constant growth.\nData: Ember via Our World in Data, CC BY.", fontsize=8.5, color=MUTED, ha="left", va="top")
fig.savefig(sys.argv[2], format="svg", bbox_inches="tight", metadata={"Date": None})
print("wrote", sys.argv[2])
