"""Hypothetical equal-stake returns and promotion-date cohorts from dataset v1.0.

Two views of the same settled picks:
    complete:    every settled pick                      (settled_picks.csv)
    update-only: settled picks with a recorded Yes update (explicit_updates.csv)
Each pick with valid decimal odds gets a hypothetical 1-unit stake. A win returns the
decimal odds (net odds - 1) and a loss returns nothing (net -1). Picks without valid
odds stay in the win/loss counts elsewhere but are left out of the returns sample.
This is a retrospective comparison, not a betting strategy or a measure of follower losses.

Run from the repository root:
    .venv/bin/python Financial/financial_analysis.py
"""

import hashlib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "Data" / "cleaned"
OUT = Path(__file__).resolve().parent / "outputs"

settled = pd.read_csv(CLEAN / "settled_picks.csv")
followup = pd.read_csv(CLEAN / "explicit_updates.csv")
summary = pd.read_csv(CLEAN / "account_summary.csv")
ACCOUNTS = summary["account"].tolist()

checks = []


def check(name, ok):
    checks.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}")


# ---- Input checks ----
# Git on Windows may check the CSVs out with CRLF endings; the manifest hashes the LF files.
manifest = dict(line.split()[::-1] for line in (CLEAN / "MANIFEST.sha256").read_text().splitlines() if line.strip())
check("input CSVs match the v1.0 manifest (line endings normalized)", all(
    hashlib.sha256((CLEAN / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
    for name, digest in manifest.items()))
check("record_id unique in both inputs", settled["record_id"].is_unique and followup["record_id"].is_unique)
check("follow-up record_ids are a subset of settled record_ids",
      set(followup["record_id"]) <= set(settled["record_id"]))
check("follow-up rows are exactly the settled rows with explicit_update = True",
      set(followup["record_id"]) == set(settled.loc[settled["explicit_update"], "record_id"]))
check("every input row is a settled WIN or LOSS",
      settled["outcome"].isin(["WIN", "LOSS"]).all() and settled["eligible_settled"].all()
      and followup["outcome"].isin(["WIN", "LOSS"]).all())
check("settled counts reconcile with account_summary (settled, wins, losses, valid odds, updates)", (
    settled.groupby("account").agg(
        settled=("record_id", "size"),
        settled_wins=("outcome", lambda o: (o == "WIN").sum()),
        settled_losses=("outcome", lambda o: (o == "LOSS").sum()),
        settled_with_valid_odds=("decimal_odds", "count"),
        explicit_updated_total=("explicit_update", "sum"))
    .reindex(ACCOUNTS)
    == summary.set_index("account")[["settled", "settled_wins", "settled_losses",
                                       "settled_with_valid_odds", "explicit_updated_total"]]
).all().all())


# ---- Returns ----
def returns(picks):
    valid = picks["decimal_odds"].notna() & (picks["decimal_odds"] > 1)
    inc = picks[valid]
    win = inc["outcome"] == "WIN"
    staked = len(inc)
    gross = inc.loc[win, "decimal_odds"].sum()
    net = gross - staked
    top = inc.loc[win, "decimal_odds"].max() if win.any() else None
    if top is None:
        roi_excl = 100 * net / staked if staked else None
    else:
        roi_excl = 100 * (net - (top - 1)) / (staked - 1) if staked > 1 else None
    return {
        "settled_picks": len(picks),
        "included_picks": staked,
        "excluded_invalid_odds": int((~valid).sum()),
        "wins": int(win.sum()),
        "losses": int((~win).sum()),
        "total_staked": staked,
        "gross_payout": round(gross, 2),
        "net_profit": round(round(gross, 2) - staked, 2),
        "roi_pct": round(100 * net / staked, 2) if staked else None,
        "largest_win_odds": round(top, 2) if top is not None else None,
        "roi_excl_largest_win_pct": round(roi_excl, 2) if roi_excl is not None else None,
        "_roi": 100 * net / staked if staked else None,
    }


def compare(label, complete_picks, update_picks):
    c, u = returns(complete_picks), returns(update_picks)
    row = {"account": label}
    row.update({f"complete_{k}": v for k, v in c.items() if not k.startswith("_")})
    row.update({f"update_{k}": v for k, v in u.items() if not k.startswith("_")})
    row["roi_difference_pp"] = round(u["_roi"] - c["_roi"], 2) if u["_roi"] is not None else None
    return row


account_rows = [compare(a, settled[settled["account"] == a], followup[followup["account"] == a]) for a in ACCOUNTS]
account_df = pd.DataFrame(account_rows)
account_df.insert(1, "account_type", summary["account_type"].values)
pooled_df = pd.DataFrame([compare("Pooled", settled, followup)])

# ---- Promotion-date cohorts (first advertised date, not update date) ----
cohort = settled.groupby("promotion_date").agg(
    settled_picks=("record_id", "size"),
    wins=("outcome", lambda o: (o == "WIN").sum()),
    losses=("outcome", lambda o: (o == "LOSS").sum()),
    explicit_updates=("explicit_update", "sum"),
    updated_wins=("explicit_update", lambda u: (u & (settled.loc[u.index, "outcome"] == "WIN")).sum()),
).reset_index()
cohort["updated_losses"] = cohort["explicit_updates"] - cohort["updated_wins"]
cohort["complete_win_rate_pct"] = (100 * cohort["wins"] / cohort["settled_picks"]).round(2)
cohort["update_only_win_rate_pct"] = (100 * cohort["updated_wins"] / cohort["explicit_updates"]
                                      .where(cohort["explicit_updates"] > 0)).round(2)
cohort["coverage_pct"] = (100 * cohort["explicit_updates"] / cohort["settled_picks"]).round(2)

# ---- Output checks ----
for name, df in (("account", account_df), ("pooled", pooled_df)):
    for view in ("complete", "update"):
        check(f"{name} {view}: stake equals included picks and included + excluded = settled",
              (df[f"{view}_total_staked"] == df[f"{view}_included_picks"]).all()
              and (df[f"{view}_included_picks"] + df[f"{view}_excluded_invalid_odds"]
                   == df[f"{view}_settled_picks"]).all())
        check(f"{name} {view}: gross payout - stake = net profit, wins + losses = included",
              ((df[f"{view}_gross_payout"] - df[f"{view}_total_staked"] - df[f"{view}_net_profit"]).abs() < 0.005).all()
              and (df[f"{view}_wins"] + df[f"{view}_losses"] == df[f"{view}_included_picks"]).all())
no_updates = account_df["update_included_picks"] == 0
check("accounts with no recorded explicit updates have undefined (blank) update ROI and difference",
      account_df.loc[no_updates, ["update_roi_pct", "roi_difference_pp"]].isna().all().all()
      and account_df.loc[~no_updates, ["update_roi_pct", "roi_difference_pp"]].notna().all().all())
summed = account_df.drop(columns=["account", "account_type"]).filter(regex="picks|wins|losses|staked|excluded").sum()
check("account rows sum to the pooled row", (summed == pooled_df[summed.index].iloc[0]).all())
check("account gross payouts sum to pooled within rounding",
      abs(account_df["complete_gross_payout"].sum() - pooled_df["complete_gross_payout"].iloc[0]) < 0.05
      and abs(account_df["update_gross_payout"].sum() - pooled_df["update_gross_payout"].iloc[0]) < 0.05)
check("cohorts cover Sep 16-29, 2019 and sum to the settled totals",
      cohort["promotion_date"].min() == "2019-09-16" and cohort["promotion_date"].max() == "2019-09-29"
      and cohort["settled_picks"].sum() == len(settled) and cohort["explicit_updates"].sum() == len(followup)
      and cohort["wins"].sum() == (settled["outcome"] == "WIN").sum())

if not all(checks):
    raise SystemExit("Checks failed; no outputs written.")

OUT.mkdir(parents=True, exist_ok=True)
account_df.to_csv(OUT / "account_returns.csv", index=False)
pooled_df.to_csv(OUT / "pooled_returns.csv", index=False)
cohort.to_csv(OUT / "promotion_date_cohorts.csv", index=False)

# ---- Figure, drawn from the written CSVs so every label matches them ----
acc = pd.read_csv(OUT / "account_returns.csv")
pool = pd.read_csv(OUT / "pooled_returns.csv")
rows = pd.concat([pool, acc], ignore_index=True)
check("figure inputs re-read from CSV match the computed tables",
      rows["complete_roi_pct"].tolist() == pooled_df["complete_roi_pct"].tolist() + account_df["complete_roi_pct"].tolist())

COMPLETE, UPDATE = "#3182bd", "#fd8d3c"
X_MAX = 500  # bars beyond this are cut at the edge and labelled with their full value
fig, ax = plt.subplots(figsize=(12, 7.2))
h = 0.38


def bar(y, value, n, color):
    shown = min(value, X_MAX)
    ax.barh(y, shown, h, color=color)
    label = f"{value:+.1f}%  (n={n:,})"
    if value > X_MAX:
        ax.text(X_MAX - 4, y, f"{label}  ►", va="center", ha="right", fontsize=8.5, color="white", weight="bold")
    else:
        ax.text(max(shown, 0) + 4, y, label, va="center", ha="left", fontsize=8.5)


labels = []
for i, r in enumerate(rows.itertuples()):
    y = len(rows) - 1 - i
    labels.append((y, r.account))
    bar(y + h / 2, r.complete_roi_pct, r.complete_included_picks, COMPLETE)
    if pd.isna(r.update_roi_pct):
        ax.text(4, y - h / 2, "no recorded explicit updates", va="center", fontsize=8.5,
                color="#868e96", style="italic")
    else:
        bar(y - h / 2, r.update_roi_pct, r.update_included_picks, UPDATE)
ax.axvline(0, color="#343a40", lw=1)
ax.axhline(len(rows) - 1.5, color="#ced4da", lw=1, ls="--")
ax.set_yticks([y for y, _ in labels], [name for _, name in labels], fontsize=10)
ax.get_yticklabels()[0].set_fontweight("bold")
ax.set_xlim(min(rows["complete_roi_pct"].min(), 0) - 10, X_MAX)
ax.set_ylim(-0.7, len(rows) - 0.3)
ax.set_xlabel("Hypothetical return on a £1 stake per pick (ROI, %)")
ax.set_title("Hypothetical equal-stake returns: complete record vs explicitly updated picks",
             fontsize=13, weight="bold", pad=28)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=COMPLETE), plt.Rectangle((0, 0), 1, 1, color=UPDATE)],
          labels=["Complete record (all settled picks with valid odds)", "Update-only (picks with a recorded Yes update)"],
          loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=9, frameon=False)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
fig.text(0.5, 0.005, "Retrospective, hypothetical £1-per-pick comparison on dataset v1.0 (UK, Sep 16-29, 2019). "
         "n = picks with valid decimal odds; ► marks a bar cut at the axis edge.\n"
         "Not a betting strategy and not a measure of follower losses.",
         ha="center", fontsize=8.5, style="italic")
fig.tight_layout(rect=(0, 0.025, 1, 1))
fig.savefig(OUT / "equal_stake_returns.png", dpi=200, bbox_inches="tight")

if not all(checks):
    raise SystemExit("Checks failed after writing outputs.")
print(f"\nAll {len(checks)} checks passed. Saved outputs to {OUT}")
print(pooled_df.drop(columns="account").T.to_string(header=False))
