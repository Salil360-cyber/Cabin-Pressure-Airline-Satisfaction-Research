"""Cabin Pressure: report charts. Run after cabin_pressure.py. Saves PNGs to outputs/charts/."""
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from pathlib import Path

OUT = Path("outputs/charts"); OUT.mkdir(parents=True, exist_ok=True)
BLUE, ORANGE, AQUA, GREY, RED = "#2a78d6", "#eb6834", "#1baf7a", "#9a9a95", "#d03b3b"
INK, INK2 = "#0b0b0b", "#52514e"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c9c8c3",
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK,
                     "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb"})
df = pd.read_csv("outputs/clean_responses.csv")
N = len(df)
NOTE = f"Public airline passenger survey (Kaggle), adult passengers, n = {N:,}"

def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / name, dpi=160, bbox_inches="tight"); plt.close(fig)

# 1. Top-2-box by attribute
t2b = pd.read_csv("outputs/top2box.csv", index_col=0)["top2box"].sort_values()
fig, ax = plt.subplots(figsize=(8, 5))
cols = [ORANGE if v < 0.5 else BLUE for v in t2b.values]
ax.barh(t2b.index, t2b.values, color=cols, height=0.65)
for i, v in enumerate(t2b.values): ax.text(v + 0.008, i, f"{v:.0%}", va="center", fontsize=9, color=INK2)
ax.axvline(0.5, color=GREY, lw=1, ls="--")
ax.set_xlim(0, 0.75); ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
ax.set_title("Top-2-box (rated 4 or 5) by service; orange = below 50%", loc="left", fontsize=11, color=INK)
fig.text(0.01, -0.02, NOTE + " · 'not applicable' answers excluded from each base", fontsize=8, color=INK2)
save(fig, "01_top2box.png")

# 2. Importance-performance matrix
d = pd.read_csv("outputs/key_drivers.csv", index_col=0)
fig, ax = plt.subplots(figsize=(8.5, 6))
qcol = {"Fix first": RED, "Protect": BLUE, "Maintain": AQUA, "Monitor": GREY}
for q, g in d.groupby("quadrant"):
    ax.scatter(g.top2box, g.correlation, s=70, color=qcol[q], label=q, edgecolor="#fcfcfb", linewidth=1.5, zorder=3)
OFFS = {"Leg Room Service": (-8, 8, "right"), "On-board Service": (6, -10, "left"),
        "Baggage Handling": (-8, 6, "right"), "In-flight Service": (6, -10, "left")}
for name, r in d.iterrows():
    dx, dy, ha = OFFS.get(name, (6, 3, "left"))
    ax.annotate(name, (r.top2box, r.correlation), xytext=(dx, dy), textcoords="offset points", fontsize=8, color=INK, ha=ha)
ax.axvline(d.top2box.median(), color=GREY, lw=1, ls="--"); ax.axhline(d.correlation.median(), color=GREY, lw=1, ls="--")
ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
ax.set_xlabel("Performance: top-2-box"); ax.set_ylabel("Importance: correlation with being satisfied")
ax.set_xlim(0.28, 0.72); ax.legend(frameon=False, loc="upper left")
ax.set_title("Importance–performance matrix: Wifi and cleanliness are 'fix first'", loc="left", fontsize=11, color=INK)
fig.text(0.01, -0.02, NOTE + " · dashed lines = medians", fontsize=8, color=INK2)
save(fig, "02_importance_performance.png")

# 3. % satisfied by travel type x class
tc = df.pivot_table(index="Class", columns="Type of Travel", values="satisfied", aggfunc="mean").loc[["Business", "Economy Plus", "Economy"]]
fig, ax = plt.subplots(figsize=(8, 3.8))
x = np.arange(len(tc)); w = 0.36
for i, (col, colr) in enumerate([("Business", BLUE), ("Personal", ORANGE)]):
    bars = ax.bar(x + (i - 0.5) * w, tc[col], width=w - 0.03, color=colr, label=f"{col} trip")
    for xi, v in zip(x, tc[col]): ax.text(xi + (i - 0.5) * w, v + 0.015, f"{v:.0%}", ha="center", fontsize=9, color=INK2)
ax.set_xticks(x, [f"{c} class" for c in tc.index]); ax.set_ylim(0, 0.85)
ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0)); ax.legend(frameon=False)
ax.set_title("Personal travellers are unhappy in every class (9–12% satisfied)", loc="left", fontsize=11, color=INK)
fig.text(0.01, -0.03, NOTE, fontsize=8, color=INK2)
save(fig, "03_travel_type_by_class.png")

# 4. Key drivers: relative importance
ri = d["relative_importance"].sort_values()
ri = ri[ri > 0]
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.barh(ri.index, ri.values, color=BLUE, height=0.65)
for i, v in enumerate(ri.values): ax.text(v + 0.004, i, f"{v:.1%}", va="center", fontsize=9, color=INK2)
ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0)); ax.set_xlim(0, 0.33)
ax.set_title("Key drivers (logistic regression, test AUC 0.907): boarding and Wifi ≈ half", loc="left", fontsize=11, color=INK)
fig.text(0.01, -0.02, NOTE + " · share of positive standardised coefficients; 3 items with negative coefficients not shown", fontsize=8, color=INK2)
save(fig, "04_key_drivers.png")

# 5. Arrival delay bands
dd = df.dropna(subset=["Arrival Delay"]).copy()
dd["band"] = pd.cut(dd["Arrival Delay"], [-1, 0, 15, 60, 1e9], labels=["On time", "1-15 min", "16-60 min", "60+ min"])
dl = dd.groupby("band", observed=True).satisfied.agg(["size", "mean"])
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.bar(dl.index, dl["mean"], color=BLUE, width=0.6)
for i, (v, n) in enumerate(zip(dl["mean"], dl["size"])): ax.text(i, v + 0.012, f"{v:.1%}\n(n={int(n):,})", ha="center", fontsize=8.5, color=INK2)
ax.set_ylim(0, 0.62); ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
ax.set_xlabel("Arrival delay")
ax.set_title("Satisfaction drops with delay, then levels off after 15 minutes", loc="left", fontsize=11, color=INK)
fig.text(0.01, -0.03, NOTE + " · 393 responses with missing delay excluded", fontsize=8, color=INK2)
save(fig, "05_delays.png")
print("Charts saved to", OUT)
