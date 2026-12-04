"""Build the complete-record and follow-up affiliation graphs from dataset v1.0.

Both graphs are weighted bipartite graphs on one shared node list:
    accounts (10)  --weight-->  bet-type/outcome categories (e.g. "Double | LOSS")
An edge weight is the number of distinct picks (record_id) behind it.
    complete graph:  every settled pick              (settled_picks.csv)
    follow-up graph: settled picks with update = Yes (explicit_updates.csv)
Categories are the bet-type/outcome pairs observed in the complete graph, so every
node has positive weight there; follow-up nodes without edges are kept as isolates.

Run from the repository root:
    .venv/bin/python Graph/build_graphs.py
"""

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


def category_id(bet_type, outcome):
    return f"{bet_type} | {outcome}"


# Shared node list: accounts in workbook order, then categories by bet type with WIN before LOSS.
accounts = summary[["account", "account_type"]].rename(columns={"account": "label"})
accounts = accounts.assign(node_id=accounts["label"], node_type="account", bet_type="", outcome="")

pairs = settled[["bet_type", "outcome"]].drop_duplicates()
pairs = pairs.assign(_o=pairs["outcome"].map({"WIN": 0, "LOSS": 1})).sort_values(["bet_type", "_o"])
categories = pairs.drop(columns="_o").assign(
    node_id=[category_id(b, o) for b, o in zip(pairs["bet_type"], pairs["outcome"])],
    node_type="category", account_type="")
categories["label"] = categories["node_id"]

cols = ["node_id", "node_type", "label", "account_type", "bet_type", "outcome"]
nodes = pd.concat([accounts[cols], categories[cols]], ignore_index=True)
nodes.insert(0, "order", range(len(nodes)))


def edge_table(picks):
    edges = (picks.groupby(["account", "bet_type", "outcome"])["record_id"].nunique()
             .rename("weight").reset_index())
    edges.insert(1, "category", [category_id(b, o) for b, o in zip(edges["bet_type"], edges["outcome"])])
    order = nodes.set_index("node_id")["order"]
    edges = edges.assign(_a=edges["account"].map(order), _c=edges["category"].map(order))
    return edges.sort_values(["_a", "_c"]).drop(columns=["_a", "_c"]).reset_index(drop=True)


complete_edges = edge_table(settled)
followup_edges = edge_table(followup)

# ---- Checks: stop if the graphs disagree with the v1.0 data ----
checks = []


def check(name, ok):
    checks.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}  {name}")


check("record_id unique in both inputs",
      settled["record_id"].is_unique and followup["record_id"].is_unique)
check("follow-up rows are exactly the settled rows with update = Yes",
      set(followup["record_id"]) == set(settled.loc[settled["explicit_update"], "record_id"]))
check("every edge endpoint is in the node list",
      set(complete_edges["account"]) | set(followup_edges["account"]) <= set(accounts["node_id"])
      and set(complete_edges["category"]) | set(followup_edges["category"]) <= set(categories["node_id"]))
check("total edge weight equals input rows (complete)", complete_edges["weight"].sum() == len(settled))
check("total edge weight equals input rows (follow-up)", followup_edges["weight"].sum() == len(followup))

deg_c = complete_edges.groupby("account")["weight"].sum()
deg_f = followup_edges.groupby("account")["weight"].sum().reindex(summary["account"], fill_value=0)
s = summary.set_index("account")
check("account weighted degree equals account_summary settled", (deg_c.reindex(s.index) == s["settled"]).all())
check("account weighted degree equals account_summary explicit_updated_total",
      (deg_f.reindex(s.index) == s["explicit_updated_total"]).all())

merged = followup_edges.merge(complete_edges, on=["account", "category"], how="left", suffixes=("_f", "_c"))
check("every follow-up edge exists in the complete graph with weight >= follow-up weight",
      merged["weight_c"].notna().all() and (merged["weight_f"] <= merged["weight_c"]).all())

if not all(ok for _, ok in checks):
    raise SystemExit("Graph checks failed; no outputs written.")

OUT.mkdir(parents=True, exist_ok=True)
nodes.to_csv(OUT / "nodes.csv", index=False)
complete_edges.to_csv(OUT / "edges_complete.csv", index=False)
followup_edges.to_csv(OUT / "edges_followup.csv", index=False)

connected_f = set(followup_edges["account"]) | set(followup_edges["category"])
isolates_f = [n for n in nodes["node_id"] if n not in connected_f]
print(f"\nNodes: {len(accounts)} accounts + {len(categories)} categories = {len(nodes)}")
print(f"Complete graph:  {len(complete_edges)} edges, total weight {complete_edges['weight'].sum()}")
print(f"Follow-up graph: {len(followup_edges)} edges, total weight {followup_edges['weight'].sum()}")
print(f"Follow-up isolates ({len(isolates_f)}): {', '.join(isolates_f)}")

# ---- Figure: same node positions and same width scale in both panels ----
y_acc = {a: i for i, a in enumerate(reversed(accounts["node_id"].tolist()))}
y_cat = {c: i * (len(accounts) - 1) / (len(categories) - 1)
         for i, c in enumerate(reversed(categories["node_id"].tolist()))}
max_w = complete_edges["weight"].max()


def draw(ax, edges, title):
    for row in edges.itertuples():
        color = "#2b8a3e" if row.outcome == "WIN" else "#c92a2a"
        ax.plot([0, 1], [y_acc[row.account], y_cat[row.category]], color=color, alpha=0.55,
                lw=0.4 + 7 * (row.weight / max_w) ** 0.5, solid_capstyle="round", zorder=1)
    linked = set(edges["account"]) | set(edges["category"])
    for nodes_y, x, ha, dx in ((y_acc, 0, "right", -0.04), (y_cat, 1, "left", 0.04)):
        for node, y in nodes_y.items():
            on = node in linked
            ax.scatter(x, y, s=60, zorder=2, color="#343a40" if on else "white",
                       edgecolors="#343a40" if on else "#adb5bd")
            ax.text(x + dx, y, node, ha=ha, va="center", fontsize=8.5, color="#212529" if on else "#adb5bd")
    ax.set_title(title, fontsize=11.5, weight="bold")
    ax.set_xlim(-0.9, 1.9)
    ax.set_ylim(-0.6, len(accounts) - 0.4)
    ax.axis("off")


fig, axes = plt.subplots(1, 2, figsize=(15, 6.5))
draw(axes[0], complete_edges, f"Complete record: {len(settled):,} settled picks")
draw(axes[1], followup_edges, f"Follow-up view: {len(followup)} picks with an explicit Yes update")
fig.text(0.5, 0.01, "Accounts (left) link to bet-type/outcome categories (right). Green = WIN, red = LOSS. "
         "Line width grows with the square root of the pick count, on the same scale in both panels. "
         "Hollow grey nodes have no recorded explicit updates.", ha="center", fontsize=9, style="italic")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "affiliation_graphs.png", dpi=200, bbox_inches="tight")
print(f"Saved outputs to {OUT}")
