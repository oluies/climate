#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "pandas", "seaborn"]
# ///
"""China's solar exports, and the CO2 they save abroad against China's own emissions.
Input: data-refresh/cn-export-offset.csv from `mill Refresh.scala chapterLExportOffset`.
Usage: python cn_export_offset.py <csv> <out.svg>"""
import sys, pandas as pd, seaborn as sns, matplotlib.pyplot as plt

PANEL, CELL, WAFER, SAVED, MUTED, TEXT = "#e1a731", "#c98a1c", "#8a5c12", "#1a7f6b", "#8a8a85", "#161d1b"

d = pd.read_csv(sys.argv[1]).set_index("year")
# Ember reports cells and wafers separately only from 2022; before that they are blank.
for col in ("cells_gw", "wafers_gw"):
    d[col] = d[col].fillna(0)
yrs = d.index

sns.set_theme(style="whitegrid", rc={"grid.color": "#ededea", "axes.edgecolor": "#c9c9c4"})
fig, (a, b) = plt.subplots(1, 2, figsize=(10.4, 4.6), gridspec_kw={"wspace": 0.32})

# Left: what China exported each year, in GW of finished-panel equivalent.
bottom = 0
for col, c, label in (("panels_gw", PANEL, "panels"), ("cells_gw", CELL, "cells"), ("wafers_gw", WAFER, "wafers")):
    a.bar(yrs, d[col], bottom=bottom, color=c, width=0.7, label=label, zorder=2)
    bottom = bottom + d[col]
for y, t in bottom.items():
    a.text(y, t + 6, f"{t:.0f}", ha="center", va="bottom", fontsize=8.5, color=TEXT)
a.set_ylabel("GW exported in the year", fontsize=10)
a.set_ylim(0, bottom.max() * 1.15)
a.legend(loc="upper left", frameon=False, fontsize=8.5)
a.set_title("China's solar exports", loc="left", fontsize=10.5, fontweight="bold", pad=10)

# Right: CO2 the exported fleet saves each year, with the low and high cases,
# and that as a share of China's own CO2 the same year.
c = d.avoided_central_mt
b.bar(yrs, c, color=SAVED, width=0.7, zorder=2)
b.vlines(yrs, d.avoided_low_mt, d.avoided_high_mt, color=TEXT, lw=1, zorder=3)
for y in yrs:
    share = c[y] / d.china_co2_mt[y] * 100
    b.text(y, d.avoided_high_mt[y] + 25, "<1%" if share < 1 else f"{share:.0f}%", ha="center", va="bottom",
           fontsize=8.5, color=SAVED, fontweight="bold")
b.set_ylabel("Mt of CO2 saved abroad in the year", fontsize=10)
b.set_ylim(0, d.avoided_high_mt.max() * 1.18)
b.set_title("What the exported fleet saves each year", loc="left", fontsize=10.5, fontweight="bold", pad=10)

for ax in (a, b):
    ax.set_xticks(yrs)
    ax.tick_params(axis="x", labelsize=8.5, rotation=0)
    ax.grid(axis="x", visible=False)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)

last = int(yrs.max())
fig.suptitle(f"China's solar exports save abroad about a tenth of what China emits", x=0.07, ha="left",
             fontsize=12.5, fontweight="bold", y=1.03)
fig.text(0.07, -0.08,
         "Left: Ember, China solar exports, GW of finished-panel equivalent; cells and wafers reported from 2022 only. Right: every GW exported\n"
         "since 2017 at 1 600 kWh a year per kW and 0.50 kg CO2 per kWh displaced (CREA's 2025 ratios); whiskers 1 300 kWh per kW at 0.40 kg and\n"
         "1 600 at 0.60. Exports before 2017 are not counted. Percentages: share of China's fossil and industry CO2 the same year\n"
         "(Global Carbon Budget via Our World in Data). Manufacturing emissions in China not subtracted.",
         fontsize=8.5, color=MUTED, ha="left", va="top")
fig.savefig(sys.argv[2], format="svg", bbox_inches="tight", metadata={"Date": None})
print("wrote", sys.argv[2])
