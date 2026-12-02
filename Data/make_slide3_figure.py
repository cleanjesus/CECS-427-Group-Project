"""Draw the Slide 3 preprocessing flow from the cleaned exports.

Run from the Group Project folder after preprocess_bets.py:
    .venv/bin/python Data/make_slide3_figure.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent
CLEAN = DATA_DIR / "cleaned"
OUT = DATA_DIR / "figures" / "slide3_pipeline.png"

summary = pd.read_csv(CLEAN / "account_summary.csv")
picks = pd.read_csv(CLEAN / "all_picks.csv")
n_ops = int((summary["account_type"] == "Operator").sum())
n_aff = int((summary["account_type"] == "Affiliate").sum())
rows = int(summary["total_rows"].sum())
settled = int(summary["settled"].sum())
wins, losses = int(summary["settled_wins"].sum()), int(summary["settled_losses"].sum())
upd_w, upd_l = int(summary["explicit_updated_wins"].sum()), int(summary["explicit_updated_losses"].sum())
excl = picks.loc[~picks["eligible_settled"], "outcome"].value_counts()

stages = [
    ("10 account worksheets", f"{n_ops} operators, {n_aff} affiliates\nUK Twitter, Sep 16-29, 2019"),
    ("Standardized table", f"{rows:,} recommendations\none row per advertised pick\nsheet + Excel row kept"),
    ("Settled picks", f"{settled:,} wins or losses\n{wins:,} W / {losses:,} L\n{settled / rows:.0%} of all picks"),
    ("Explicit updates", f"{upd_w + upd_l} picks with outcome\nupdate = Yes\n{upd_w} W / {upd_l} L"),
]
side_notes = [
    "12 non-data rows skipped\n(footer averages, time stamps)",
    f"{rows - settled} excluded: {excl.get('UNRESOLVED', 0)} unresolved,\n"
    f"{excl.get('VOID', 0)} void, {excl.get('AMBIGUOUS', 0)} mixed, {excl.get('MISSING', 0)} blank",
    f"{settled - upd_w - upd_l:,} settled picks\nwithout a recorded Yes update",
]

fig, ax = plt.subplots(figsize=(14, 4.6))
ax.set_xlim(0, 14)
ax.set_ylim(0, 4.6)
ax.axis("off")
box_w, box_h, gap, y = 2.9, 2.1, 0.6, 1.9
colors = ["#dbe9f6", "#c6dbef", "#9ecae1", "#fdae6b"]
for i, ((title, body), color) in enumerate(zip(stages, colors)):
    x = 0.3 + i * (box_w + gap)
    ax.add_patch(FancyBboxPatch((x, y), box_w, box_h, boxstyle="round,pad=0.05",
                                fc=color, ec="#333333", lw=1.2))
    ax.text(x + box_w / 2, y + box_h - 0.35, title, ha="center", va="center",
            fontsize=12, weight="bold")
    ax.text(x + box_w / 2, y + box_h / 2 - 0.2, body, ha="center", va="center", fontsize=10.5)
    if i < len(stages) - 1:
        ax.annotate("", xy=(x + box_w + gap - 0.05, y + box_h / 2), xytext=(x + box_w + 0.05, y + box_h / 2),
                    arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#333333"))
        ax.text(x + box_w + gap / 2, y - 0.55, side_notes[i], ha="center", va="top",
                fontsize=9, color="#555555")
ax.text(6.8, 4.45, "From raw workbook to analysis-ready subsets", ha="center", va="center",
        fontsize=14, weight="bold")
ax.text(6.8, 0.12, f"Pilot check reproduced: Football Tips 29 W / 96 L settled, 12 / 0 explicitly updated. "
        f"Settled win rate {wins / settled:.1%} overall vs {upd_w / (upd_w + upd_l):.1%} among explicit updates.",
        ha="center", va="center", fontsize=9.5, style="italic")

OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=200, bbox_inches="tight")
print(f"Saved {OUT}")
