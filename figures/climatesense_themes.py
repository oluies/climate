#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "pandas", "seaborn"]
# ///
"""What European fact-checkers have checked under "clean energy won't work", by theme.
Input: data-refresh/climatesense-themes.csv from `mill Refresh.scala chapter28bFactChecks`.
Usage: python climatesense_themes.py <csv> <out.svg>"""
import sys, pandas as pd, seaborn as sns, matplotlib.pyplot as plt

BAR, SYSTEM, MUTED, TEXT = "#8a8a85", "#2a78d6", "#8a8a85", "#161d1b"
SYSTEM_THEME = "Reliability, backup and price"

d = pd.read_csv(sys.argv[1])
d = d[d.n > 0].sort_values("n")
total = int(d.n.sum())

sns.set_theme(style="whitegrid", rc={"grid.color": "#ededea", "axes.edgecolor": "#c9c9c4"})
fig, ax = plt.subplots(figsize=(8.4, 3.9))
colours = [SYSTEM if t == SYSTEM_THEME else BAR for t in d.theme]
ax.barh(d.theme, d.n, color=colours, height=0.6, zorder=2)
for t, n, c in zip(d.theme, d.n, colours):
    ax.text(n + 0.8, t, f"{n}  ({n / total * 100:.0f}%)", va="center", fontsize=9, color=TEXT if c == BAR else SYSTEM,
            fontweight="bold" if c == SYSTEM else "normal")
ax.set_xlim(0, d.n.max() * 1.25)
ax.set_xlabel("fact-checks, 2019 to 2026", fontsize=10)
ax.grid(axis="y", visible=False)
ax.tick_params(axis="y", length=0, labelsize=9.5)
for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
fig.suptitle("What Europe's fact-checkers check about clean energy", x=0.02, ha="left", fontsize=12.5,
             fontweight="bold", y=1.02)
fig.text(0.02, -0.04,
         f"{total} fact-checks of claims tagged \"clean energy won't work\" (CARDS 4.4) by twelve European fact-checking organisations,\n"
         "themes assigned by hand. Data: ClimateSense knowledge graph. Whether a claim was found false is not part of the selection.",
         fontsize=8.5, color=MUTED, ha="left", va="top")
fig.savefig(sys.argv[2], format="svg", bbox_inches="tight", metadata={"Date": None})
print("wrote", sys.argv[2])
