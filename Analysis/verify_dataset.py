
import csv
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "Data" / "cleaned"

settled_file = DATA / "settled_picks.csv"
summary_file = DATA / "account_summary.csv"

with open(settled_file, newline="", encoding="utf-8-sig") as f:
    picks = list(csv.DictReader(f))

with open(summary_file, newline="", encoding="utf-8-sig") as f:
    summaries = list(csv.DictReader(f))

def is_true(value):
    return value.strip().lower() == "true"


def count_outcomes(records):
    return Counter(r["outcome"] for r in records)


results = []

def report(message):
    print(message)
    results.append(message)


report("MEMBER 7 - DATASET VERIFICATION")
report("=" * 45)

outcomes = count_outcomes(picks)

report("\nOVERALL COUNTS")
report(f"Settled picks: {len(picks)}")
report(f"Wins: {outcomes['WIN']}")
report(f"Losses: {outcomes['LOSS']}")

explicit = [
    r for r in picks
    if is_true(r["explicit_update"])
]

explicit_outcomes = count_outcomes(explicit)

report("\nEXPLICIT UPDATE COUNTS")
report(f"Explicit updates: {len(explicit)}")
report(f"Updated wins: {explicit_outcomes['WIN']}")
report(f"Updated losses: {explicit_outcomes['LOSS']}")

statuses = Counter(r["update_status"] for r in picks)

report("\nUPDATE STATUS COUNTS")

for status, count in sorted(statuses.items()):
    report(f"{status}: {count}")

partial = [
    r for r in picks
    if r["update_status"] == "PARTIAL"
]

report("\nPARTIAL UPDATE COUNTS")
report(f"Partial records: {len(partial)}")
report(f"Partial outcomes: {dict(count_outcomes(partial))}")

report("\nPILOT EXAMPLES")

for account in ["Football Tips", "FootyAccumulators"]:

    account_picks = [
        r for r in picks
        if r["account"] == account
    ]

    account_outcomes = count_outcomes(account_picks)

    account_explicit = [
        r for r in account_picks
        if is_true(r["explicit_update"])
    ]

    explicit_results = count_outcomes(account_explicit)

    report(f"\n{account}")
    report(
        f"Complete record: "
        f"{account_outcomes['WIN']} wins / "
        f"{account_outcomes['LOSS']} losses"
    )
    report(
        f"Explicit updates: "
        f"{explicit_results['WIN']} wins / "
        f"{explicit_results['LOSS']} losses"
    )

report("\nACCOUNT SUMMARY COMPARISON")

summary_by_account = {
    r["account"]: r for r in summaries
}

grouped = defaultdict(list)

for r in picks:
    grouped[r["account"]].append(r)

all_match = True

for account, records in grouped.items():

    row = summary_by_account[account]

    account_outcomes = count_outcomes(records)

    updated = [
        r for r in records
        if is_true(r["explicit_update"])
    ]

    updated_outcomes = count_outcomes(updated)

    checks = {
        "settled": len(records),
        "settled_wins": account_outcomes["WIN"],
        "settled_losses": account_outcomes["LOSS"],
        "explicit_updated_wins": updated_outcomes["WIN"],
        "explicit_updated_losses": updated_outcomes["LOSS"],
    }

    mismatches = []

    for column, calculated in checks.items():
        expected = int(row[column])

        if calculated != expected:
            mismatches.append(
                f"{column}: calculated {calculated}, "
                f"summary {expected}"
            )

    if mismatches:
        all_match = False
        report(f"FAIL - {account}: {'; '.join(mismatches)}")
    else:
        report(f"PASS - {account}")

report("\nVALIDATION")

checks = [
    ("Total settled picks", len(picks) == 3558),
    ("Total wins", outcomes["WIN"] == 715),
    ("Total losses", outcomes["LOSS"] == 2843),
    ("Explicit updates", len(explicit) == 168),
    ("Updated wins", explicit_outcomes["WIN"] == 140),
    ("Updated losses", explicit_outcomes["LOSS"] == 28),
    ("All account summaries match", all_match),
]

for name, passed in checks:
    report(f"{'PASS' if passed else 'FAIL'} - {name}")

output = ROOT / "Analysis" / "results" / "dataset_verification.txt"

output.write_text(
    "\n".join(results),
    encoding="utf-8"
)

print(f"\nResults saved to: {output}")
