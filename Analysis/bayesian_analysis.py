
import csv
from pathlib import Path
from collections import defaultdict
import matplotlib.pyplot as plt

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
    total = len(records)

    wins = sum(1 for r in records if r["outcome"] == "WIN")
    losses = sum(1 for r in records if r["outcome"] == "LOSS")

    updated = [r for r in records if is_true(r["explicit_update"])]

    updated_wins = sum(1 for r in updated if r["outcome"] == "WIN")
    updated_losses = sum(1 for r in updated if r["outcome"] == "LOSS")

    p_win = wins / total if total else None

    p_update_given_win = updated_wins / wins if wins else None

    p_update_given_loss = updated_losses / losses if losses else None

    p_update = len(updated) / total if total else None

    if len(updated) > 0:
        p_win_given_update = (
            p_update_given_win * p_win / p_update
        )
    else:
        p_win_given_update = None

    # Difference between updated and overall win rates
    if p_win_given_update is not None and p_win is not None:
        gap = (p_win_given_update - p_win) * 100
    else:
        gap = None

    return {
        "account": records[0]["account"],
        "settled": total,
        "wins": wins,
        "losses": losses,
        "explicit_updates": len(updated),
        "updated_wins": updated_wins,
        "updated_losses": updated_losses,
        "p_win": p_win,
        "p_update_given_win": p_update_given_win,
        "p_update_given_loss": p_update_given_loss,
        "p_update": p_update,
        "p_win_given_update": p_win_given_update,
        "gap_pp": gap,
    }


results = []

for account, records in sorted(grouped.items()):
    results.append(analyze(records))


overall = analyze(picks)


def percent(value):
    if value is None:
        return "N/A"
    return f"{value * 100:.2f}%"


lines = []

def report(message=""):
    print(message)
    lines.append(message)


report("MEMBER 7 - BAYESIAN ANALYSIS")
report("=" * 65)

report("\nOVERALL DATASET")
report(f"Settled picks: {overall['settled']}")
report(f"Wins: {overall['wins']}")
report(f"Losses: {overall['losses']}")
report(f"Explicit updates: {overall['explicit_updates']}")
report(f"Overall win rate P(W): {percent(overall['p_win'])}")
report(f"Updated win rate P(W|U): {percent(overall['p_win_given_update'])}")
report(f"Difference: {overall['gap_pp']:.2f} percentage points")

report("\nACCOUNT-LEVEL BAYESIAN RESULTS")

for result in results:
    report("\n" + "-" * 65)
    report(result["account"])
    report(f"Settled picks: {result['settled']}")
    report(f"Wins: {result['wins']}")
    report(f"Losses: {result['losses']}")
    report(f"Explicit updates: {result['explicit_updates']}")
    report(f"Updated wins: {result['updated_wins']}")
    report(f"Updated losses: {result['updated_losses']}")

    report(f"P(W): {percent(result['p_win'])}")
    report(f"P(U|W): {percent(result['p_update_given_win'])}")
    report(f"P(U|L): {percent(result['p_update_given_loss'])}")
    report(f"P(U): {percent(result['p_update'])}")
    report(f"P(W|U): {percent(result['p_win_given_update'])}")

    if result["gap_pp"] is not None:
        report(f"Updated vs. overall gap: {result['gap_pp']:+.2f} percentage points")
    else:
        report("Updated vs. overall gap: N/A (no explicit updates)")


csv_file = RESULTS / "bayesian_account_results.csv"

fieldnames = list(results[0].keys())

with open(csv_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

comparison_file = RESULTS / "bayesian_account_comparison.csv"

with open(comparison_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)

    writer.writerow([
        "Account",
        "Complete-record wins and losses",
        "Complete-record win rate",
        "Explicit-update wins and losses",
        "Explicit-update win rate",
        "Difference (percentage points)"
    ])

    for r in results:
        complete_record = (
            f"{r['wins']} wins / {r['losses']} losses"
        )

        explicit_record = (
            f"{r['updated_wins']} wins / "
            f"{r['updated_losses']} losses"
        )

        complete_rate = percent(r["p_win"])
        update_rate = percent(r["p_win_given_update"])

        difference = (
            f"{r['gap_pp']:+.2f}"
            if r["gap_pp"] is not None
            else "N/A"
        )

        writer.writerow([
            r["account"],
            complete_record,
            complete_rate,
            explicit_record,
            update_rate,
            difference
        ])

print(f"Comparison table saved to: {comparison_file}")

chart_results = [
    r for r in results
    if r["p_win_given_update"] is not None
]

accounts = [r["account"] for r in chart_results]

complete_rates = [
    r["p_win"] * 100 for r in chart_results
]

update_rates = [
    r["p_win_given_update"] * 100 for r in chart_results
]

x = range(len(accounts))
width = 0.38

plt.figure(figsize=(12, 7))

plt.bar(
    [i - width / 2 for i in x],
    complete_rates,
    width,
    label="Complete-record win rate"
)

plt.bar(
    [i + width / 2 for i in x],
    update_rates,
    width,
    label="Explicit-update win rate"
)

plt.xticks(list(x), accounts, rotation=35, ha="right")
plt.ylabel("Win rate (%)")
plt.xlabel("Account")
plt.title("Complete-Record vs. Explicit-Update Win Rates")
plt.ylim(0, 105)
plt.legend()
plt.tight_layout()

chart_file = RESULTS / "bayesian_win_rate_comparison.png"

plt.savefig(chart_file, dpi=300)
plt.close()

print(f"Comparison chart saved to: {chart_file}")

football = next(
    r for r in results
    if r["account"] == "Football Tips"
)

report("\n" + "=" * 65)
report("FOOTBALL TIPS - WORKED BAYES' RULE EXAMPLE")
report("=" * 65)

report("Complete record: 29 wins and 96 losses")
report("Explicit updates: 12 wins and 0 losses")

report("\nStep 1: Calculate P(W)")
report("P(W) = 29 / 125 = 0.2320 (23.20%)")

report("\nStep 2: Calculate P(U|W)")
report("P(U|W) = 12 / 29 = 0.4138 (41.38%)")

report("\nStep 3: Calculate P(U)")
report("P(U) = 12 / 125 = 0.0960 (9.60%)")

report("\nStep 4: Apply Bayes' rule")
report("P(W|U) = P(U|W) * P(W) / P(U)")
report("P(W|U) = (12/29 * 29/125) / (12/125)")
report("P(W|U) = 0.096 / 0.096")
report("P(W|U) = 1.0000 = 100.00%")

report("\nStep 5: Calculate the percentage-point difference")
report("100.00% - 23.20% = 76.80 percentage points")

report("\nInterpretation:")
report(
    "All 12 explicitly updated Football Tips picks were wins, "
    "while the complete record had a 23.20% win rate."
)

txt_file = RESULTS / "bayesian_analysis.txt"

with open(txt_file, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))


report("\n" + "=" * 65)
report("FILES SAVED")
report(str(csv_file))
report(str(txt_file))
