
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Data" / "cleaned"
RESULTS = ROOT / "Analysis" / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

settled_file = DATA / "settled_picks.csv"

with open(settled_file, newline="", encoding="utf-8-sig") as f:
    picks = list(csv.DictReader(f))

# Find records with partial updates
partial_records = [
    r for r in picks
    if r["update_status"].strip().upper() == "PARTIAL"
]

# Find all explicit YES updates
explicit_records = [
    r for r in picks
    if r["update_status"].strip().upper() == "YES"
]

# Combine explicit YES and PARTIAL records
combined_records = explicit_records + partial_records

def count_wins(records):
    return sum(1 for r in records if r["outcome"] == "WIN")

def count_losses(records):
    return sum(1 for r in records if r["outcome"] == "LOSS")

def win_rate(records):
    if not records:
        return 0
    return count_wins(records) / len(records) * 100

# Calculate results
explicit_wins = count_wins(explicit_records)
explicit_losses = count_losses(explicit_records)

combined_wins = count_wins(combined_records)
combined_losses = count_losses(combined_records)

partial_wins = count_wins(partial_records)
partial_losses = count_losses(partial_records)

rate_without_partials = win_rate(explicit_records)
rate_with_partials = win_rate(combined_records)

difference = rate_with_partials - rate_without_partials

lines = []

def report(message=""):
    print(message)
    lines.append(message)

report("MEMBER 7 - PARTIAL UPDATE ANALYSIS")
report("=" * 60)

report("\nPARTIAL UPDATE RECORDS")
report(f"Number of partial updates: {len(partial_records)}")

for r in partial_records:
    report(
        f"Account: {r['account']} | "
        f"Outcome: {r['outcome']}"
    )

report("\nEXCLUDING PARTIAL UPDATES")
report(f"Explicit updates: {len(explicit_records)}")
report(f"Wins: {explicit_wins}")
report(f"Losses: {explicit_losses}")
report(f"Win rate: {rate_without_partials:.2f}%")

report("\nINCLUDING PARTIAL UPDATES")
report(f"Combined updates: {len(combined_records)}")
report(f"Wins: {combined_wins}")
report(f"Losses: {combined_losses}")
report(f"Win rate: {rate_with_partials:.2f}%")

report("\nSENSITIVITY COMPARISON")
report(
    f"Change in win rate: {difference:+.2f} "
    "percentage points"
)

report("\nINTERPRETATION")
report(
    "Including partial updates lowers the update-only "
    "win rate because the partial records are losses."
)

report(
    "The primary analysis uses explicit YES updates. "
    "Including partial updates is a separate sensitivity check."
)

txt_file = RESULTS / "partial_update_analysis.txt"

with open(txt_file, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"\nResults saved to: {txt_file}")
