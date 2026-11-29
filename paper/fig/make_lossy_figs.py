"""Figures for the lossy-crowzip benchmark. Reads paper/lossy_offline.csv and paper/lossy_llm.csv."""
import csv, os
from collections import defaultdict
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H)
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#999", "xtick.color": "#666", "ytick.color": "#666"})
COL = {("typo", "False"): "#ee7fac", ("typo", "True"): "#f47230", ("devowel", "True"): "#6a4ce2",
       ("truncate", "True"): "#f2a600", ("drop", "True"): "#257de0"}
LAB = {("typo", "False"): "typos, anchors unprotected", ("typo", "True"): "typos, anchors protected",
       ("devowel", "True"): "drop vowels, protected", ("truncate", "True"): "truncate words, protected",
       ("drop", "True"): "drop whole words, protected"}

off = [r for r in csv.DictReader(open(f"{P}/lossy_offline.csv")) if r["base"] == "crow"]
fig, ax = plt.subplots(figsize=(6.2, 3.0))
for key, c in COL.items():
    rs = [r for r in off if (r["mode"], r["protect"]) == key]
    ax.plot([100 * float(r["rate"]) for r in rs], [float(r["token_change_vs_english"]) for r in rs], color=c, lw=2,
            marker="o", ms=4, label=LAB[key])
ax.axhline(0, color="#191919", lw=0.8); ax.text(91, 1.5, "English", fontsize=8, color="#191919", ha="right")
ax.axhline(-12.26, color="#257de0", lw=0.8, ls="--"); ax.text(91, -10.8, "lossless crow code", fontsize=8, color="#257de0", ha="right")
ax.axvspan(35, 90, color="#f2a600", alpha=0.08, lw=0)
ax.set_xlabel("Share of words degraded (%)"); ax.set_ylabel("Total tokens vs. English (%)")
ax.set_xlim(0, 92); ax.grid(color="#eee"); ax.set_axisbelow(True)
ax.legend(fontsize=7.5, frameon=False, loc="lower left")
fig.tight_layout(); fig.savefig(f"{H}/lossy_tokens.pdf"); fig.savefig(f"{H}/lossy_tokens.svg")

if os.path.exists(f"{P}/lossy_llm.csv"):
    rows = list(csv.DictReader(open(f"{P}/lossy_llm.csv")))
    agg = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
    for r in rows:
        a = agg[(r["mode"], r["protect"], float(r["rate"]))]
        a[0] += float(r["chrf"]); a[1] += 1; a[2] += int(r["anchors_recovered"]); a[3] += int(r["anchors"])
        a[4] += int(r["noisy_tokens"]); a[5] += int(r["english_tokens"])
    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.8))
    for key in [("typo", "False"), ("typo", "True"), ("drop", "True")]:
        pts = sorted((k[2], v) for k, v in agg.items() if (k[0], k[1]) == key or k[0] == "none")
        if len(pts) < 2: continue
        x = [100 * p[0] for p in pts]
        axs[0].plot(x, [v[0] / v[1] for _, v in pts], color=COL[key], lw=2, marker="o", ms=4, label=LAB[key])
        axs[1].plot(x, [100 * v[2] / max(v[3], 1) for _, v in pts], color=COL[key], lw=2, marker="o", ms=4)
    axs[0].set_ylabel("Restoration chrF (0–100)"); axs[1].set_ylabel("Key ids recovered (%)")
    for a in axs:
        a.set_xlabel("Share of words degraded (%)"); a.grid(color="#eee"); a.set_axisbelow(True); a.axvspan(35, 90, color="#f2a600", alpha=0.08, lw=0)
    axs[1].set_ylim(0, 105); axs[0].legend(fontsize=7, frameon=False, loc="lower left")
    fig.tight_layout(); fig.savefig(f"{H}/lossy_restore.pdf"); fig.savefig(f"{H}/lossy_restore.svg")
    # frontier
    fig, ax = plt.subplots(figsize=(4.8, 3.0))
    for key in [("typo", "False"), ("typo", "True"), ("drop", "True")]:
        pts = sorted((k[2], v) for k, v in agg.items() if (k[0], k[1]) == key or k[0] == "none")
        if len(pts) < 2: continue
        xs = [100 * (1 - v[4] / v[5]) for _, v in pts]; ys = [v[0] / v[1] for _, v in pts]
        ax.plot(xs, ys, color=COL[key], lw=2, marker="o", ms=4, label=LAB[key])
        for (rt, _), xx, yy in zip(pts, xs, ys):
            if rt in (0.35, 0.9): ax.annotate(f"{int(rt*100)}%", (xx, yy), xytext=(4, 4), textcoords="offset points", fontsize=7, color="#666")
    ax.set_xlabel("Tokens saved vs. English (%)"); ax.set_ylabel("Restoration chrF")
    ax.grid(color="#eee"); ax.set_axisbelow(True); ax.legend(fontsize=7, frameon=False)
    fig.tight_layout(); fig.savefig(f"{H}/lossy_frontier.pdf"); fig.savefig(f"{H}/lossy_frontier.svg")
print("figs ok")
