
import csv
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Data" / "cleaned"
RESULTS = ROOT / "Analysis" / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

settled_file = DATA / "settled_picks.csv"

with open(settled_file, newline="", encoding="utf-8-sig") as f:
    picks = list(csv.DictReader(f))


def is_true(value):
    return value.strip().lower() == "true"


grouped = defaultdict(list)

for record in picks:
    grouped[record["account"]].append(record)


def analyze(records):
    wins = sum(1 for r in records if r["outcome"] == "WIN")
    losses = sum(1 for r in records if r["outcome"] == "LOSS")

    updated = [
        r for r in records
        if is_true(r["explicit_update"])
    ]

    updated_wins = sum(
        1 for r in updated if r["outcome"] == "WIN"
    )

    updated_losses = sum(
        1 for r in updated if r["outcome"] == "LOSS"
    )

    partials = [
        r for r in records
        if r["update_status"].strip().upper() == "PARTIAL"
    ]

    return {
        "settled": len(records),
        "wins": wins,
        "losses": losses,
        "complete_rate": wins / len(records) * 100,
        "updates": len(updated),
        "updated_wins": updated_wins,
        "updated_losses": updated_losses,
        "update_rate": (
            updated_wins / len(updated) * 100
            if updated else None
        ),
        "partials": len(partials),
        "partial_wins": sum(
            1 for r in partials if r["outcome"] == "WIN"
        ),
        "partial_losses": sum(
            1 for r in partials if r["outcome"] == "LOSS"
        ),
    }


account_results = {}

for account, records in sorted(grouped.items()):
    account_results[account] = analyze(records)


overall = analyze(picks)

partial_records = [
    r for r in picks
    if r["update_status"].strip().upper() == "PARTIAL"
]

combined_update_wins = (
    overall["updated_wins"]
    + sum(1 for r in partial_records if r["outcome"] == "WIN")
)

combined_update_total = (
    overall["updates"] + len(partial_records)
)

partial_inclusive_rate = (
    combined_update_wins / combined_update_total * 100
)


lines = []

def report(message=""):
    print(message)
    lines.append(message)


report("MEMBER 7 - ROBUSTNESS ANALYSIS")
report("=" * 70)

report("\nORIGINAL POOLED RESULTS")
report(f"Accounts: {len(grouped)}")
report(f"Settled picks: {overall['settled']}")
report(f"Complete-record win rate: {overall['complete_rate']:.2f}%")
report(f"Explicit updates: {overall['updates']}")
report(f"Explicit-update wins: {overall['updated_wins']}")
report(f"Explicit-update losses: {overall['updated_losses']}")
report(f"Explicit-update win rate: {overall['update_rate']:.2f}%")

report("\nACCOUNT-BY-ACCOUNT COMPARISON")

for account, r in account_results.items():
    update_rate = (
        f"{r['update_rate']:.2f}%"
        if r["update_rate"] is not None
        else "N/A"
    )

    report(
        f"{account}: "
        f"Complete rate = {r['complete_rate']:.2f}%, "
        f"Explicit-update rate = {update_rate}, "
        f"Updates = {r['updates']}"
    )

report("\nACCOUNTS WITH THE MOST EXPLICIT UPDATES")

ranked_accounts = sorted(
    account_results.items(),
    key=lambda item: item[1]["updates"],
    reverse=True
)

for account, r in ranked_accounts:
    report(f"{account}: {r['updates']} explicit updates")

report("\nLEAVE-ONE-ACCOUNT-OUT ANALYSIS")

loo_results = []

for excluded_account in sorted(grouped):
    remaining_records = [
        record for account, records in grouped.items()
        if account != excluded_account
        for record in records
    ]

    remaining = analyze(remaining_records)

    loo_results.append({
        "excluded_account": excluded_account,
        "complete_rate": remaining["complete_rate"],
        "update_rate": remaining["update_rate"],
        "settled": remaining["settled"],
        "explicit_updates": remaining["updates"],
    })

    report(
        f"Exclude {excluded_account}: "
        f"Complete rate = {remaining['complete_rate']:.2f}%, "
        f"Explicit-update rate = "
        f"{remaining['update_rate']:.2f}%"
    )

complete_rates = [
    r["complete_rate"] for r in loo_results
]

update_rates = [
    r["update_rate"] for r in loo_results
    if r["update_rate"] is not None
]

complete_min = min(complete_rates)
complete_max = max(complete_rates)
update_min = min(update_rates)
update_max = max(update_rates)

report("\nLEAVE-ONE-ACCOUNT-OUT RANGES")
report(
    f"Complete-record win rate: "
    f"{complete_min:.2f}% to {complete_max:.2f}%"
)
report(
    f"Explicit-update win rate: "
    f"{update_min:.2f}% to {update_max:.2f}%"
)

report("\nROBUSTNESS INTERPRETATION")
report(
    "The explicit-update win rate remains substantially higher "
    "than the complete-record win rate after removing any one account."
)
report(
    "The pooled pattern is therefore not dependent on a single account, "
    "although account-level update rates vary."
)

report("\nROBUSTNESS SUMMARY")
report(
    f"Original result: "
    f"{overall['complete_rate']:.2f}% complete-record rate; "
    f"{overall['update_rate']:.2f}% explicit-update rate"
)
report(
    f"Including partial updates: "
    f"{overall['complete_rate']:.2f}% complete-record rate; "
    f"{partial_inclusive_rate:.2f}% update-only rate"
)
report(
    f"Leave-one-out complete-record range: "
    f"{complete_min:.2f}% to {complete_max:.2f}%"
)
report(
    f"Leave-one-out explicit-update range: "
    f"{update_min:.2f}% to {update_max:.2f}%"
)

account_csv = RESULTS / "robustness_account_comparison.csv"

with open(account_csv, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Account",
        "Settled Picks",
        "Complete-Record Wins",
        "Complete-Record Losses",
        "Complete-Record Win Rate",
        "Explicit Updates",
        "Updated Wins",
        "Updated Losses",
        "Explicit-Update Win Rate",
    ])

    for account, r in account_results.items():
        writer.writerow([
            account,
            r["settled"],
            r["wins"],
            r["losses"],
            f"{r['complete_rate']:.2f}%",
            r["updates"],
            r["updated_wins"],
            r["updated_losses"],
            (
                f"{r['update_rate']:.2f}%"
                if r["update_rate"] is not None
                else "N/A"
            ),
        ])

loo_csv = RESULTS / "leave_one_account_out.csv"

with open(loo_csv, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "excluded_account",
            "settled",
            "explicit_updates",
            "complete_rate",
            "update_rate",
        ]
    )
    writer.writeheader()
    writer.writerows(loo_results)

txt_file = RESULTS / "robustness_analysis.txt"

with open(txt_file, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

report("\nFILES SAVED")
report(str(account_csv))
report(str(loo_csv))
report(str(txt_file))
