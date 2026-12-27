#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "pandas", "seaborn"]
# ///
"""What industry pays for electricity: the EU-27, two Nordic countries, the US and China.
Input: data-refresh/industrial-price.csv from `mill Refresh.scala chapter28bIndustrialPrice`.
Usage: python industrial_price.py <csv> <out.svg>"""
import sys, pandas as pd, seaborn as sns, matplotlib.pyplot as plt

EU, US, CN, SE, FI, MUTED, TEXT = "#2a78d6", "#8a5cc2", "#eb6834", "#1a7f6b", "#5aa469", "#8a8a85", "#161d1b"

d = pd.read_csv(sys.argv[1])
s = {k: g.set_index("year") for k, g in d.groupby("series")}
eu_ic, eu_if, us = s["EU27_2020-IC"].eur_mwh, s["EU27_2020-IF"].eur_mwh, s["US"].eur_mwh
cn = s["CN"].iloc[0]
cn_year = int(s["CN"].index[0])
last = int(max(g.index.max() for g in s.values()))   # for the axis; each line is labelled at its own end

sns.set_theme(style="whitegrid", rc={"grid.color": "#ededea", "axes.edgecolor": "#c9c9c4"})
fig, ax = plt.subplots(figsize=(8.8, 5.0))

ax.fill_between(eu_ic.index, eu_if.values, eu_ic.values, color=EU, alpha=0.12, lw=0, zorder=1)
ax.plot(eu_ic.index, eu_ic.values, color=EU, lw=2.4, zorder=3)
ax.plot(eu_if.index, eu_if.values, color=EU, lw=2.4, ls=(0, (4, 2)), zorder=3)
ax.plot(us.index, us.values, color=US, lw=2.4, zorder=3)
for key, c in (("SE-IC", SE), ("FI-IC", FI)):
    v = s[key].eur_mwh
    ax.plot(v.index, v.values, color=c, lw=1.3, zorder=2)

# China: one point, the 2024 national average as a dot and the May 2025 provincial range as a bar.
ax.vlines(cn_year, cn.low, cn.high, color=CN, lw=6, alpha=0.35, zorder=2)
ax.scatter([cn_year], [cn.eur_mwh], color=CN, s=46, zorder=4)
ax.text(cn_year - 0.25, cn.low - 3, f"China: {cn_year} average {cn.eur_mwh:.0f},\n2025 provinces {cn.low:.0f} to {cn.high:.0f}",
        color=CN, fontsize=8.5, ha="right", va="top", fontweight="bold")

def end(v, label, c, dy=0.0, bold=True):
    y = int(v.index.max())
    ax.scatter([y], [v[y]], color=c, s=22, zorder=4)
    ax.text(last + 0.3, v[y] + dy, f"{label}  {v[y]:.0f}" + ("" if y == last else f" ({y})"), color=c, va="center", fontsize=9,
            fontweight="bold" if bold else "normal")

end(eu_ic, "EU-27, mid-sized users", EU)
end(eu_if, "EU-27, energy-intensive", EU, dy=4)
end(s["SE-IC"].eur_mwh, "Sweden, mid-sized", SE, dy=3, bold=False)
end(us, "United States", US, dy=-6)
end(s["FI-IC"].eur_mwh, "Finland, mid-sized", FI, dy=5, bold=False)

ax.set_xlim(2015, last + 4.6)
ax.set_xticks(range(2015, last + 1, 2))
ax.set_ylim(0, 230)
ax.set_ylabel("euros per MWh, before VAT", fontsize=10)
ax.grid(axis="x", visible=False)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fig.suptitle("What industry pays for electricity", x=0.07, ha="left", fontsize=12.5, fontweight="bold", y=0.99)
fig.text(0.07, -0.02,
         "EU and Nordic: Eurostat nrg_pc_205, excluding VAT and recoverable taxes; mid-sized is band IC (500 to 1 999 MWh a year),\n"
         "energy-intensive is band IF (70 000 to 149 999 MWh). United States: EIA, average industrial retail price. China: China Briefing,\n"
         "national average and provincial single-part tariffs. Dollars and yuan at the ECB's annual average rate.",
         fontsize=8.5, color=MUTED, ha="left", va="top")
fig.savefig(sys.argv[2], format="svg", bbox_inches="tight", metadata={"Date": None})
print("wrote", sys.argv[2])
