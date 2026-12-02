"""Combine and clean the SocialMediaBetTracker workbook for "The Bets You Never Hear About".

Run from the Group Project folder:
    .venv/bin/python Data/preprocess_bets.py

Reads Data/raw/SocialMediaBetTracker.xlsx (never modified), writes four CSVs and a
checksum manifest to Data/cleaned/, then prints validation results. Exit code is 1 if
any validation check fails.
"""

import hashlib
import sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path

import openpyxl
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent
RAW_PATH = DATA_DIR / "raw" / "SocialMediaBetTracker.xlsx"
OUT_DIR = DATA_DIR / "cleaned"
RAW_SHA256 = "2b2e81cac717093e45eded5b5f5d120652a25b77e4391e51aaad4c9858bf0a83"

# Account worksheets in workbook order. Types match the workbook's own Summaries sheet
# (operator total 1,950 rows and affiliate total 1,955 rows); pending Member 3 confirmation.
ACCOUNT_SHEETS = {
    "SkyBet": "Operator",
    "PaddyPower": "Operator",
    "Bet365": "Operator",
    "Coral": "Operator",
    "William Hill": "Operator",
    "FootyAccumulators": "Affiliate",
    "FootySuperTips": "Affiliate",
    "Winners Enclosure": "Affiliate",
    "My Racing Tips": "Affiliate",
    "Football Tips": "Affiliate",
}
NON_ACCOUNT_SHEETS = {
    "Summaries": "Authors' aggregate tables, not recommendation rows",
    "Odds": "Authors' odds working sheet, not recommendation rows",
}

# Columns A-J are the recorded fields. Columns K onward hold the authors' helper
# formulas (stake, returns, indicator columns) and are not imported.
HEADER_MAP = {
    "Date First Advertised": "promotion_date_raw",
    "Bet Advertised": "bet_description",
    "Type of Bet": "bet_type_raw",
    "Decimal Odds": "decimal_odds_raw",
    "Win/Lose": "outcome_raw",
    "How Many Times Advertised": "promotion_count_raw",
    "How Many Times (tweets) Advertised": "promotion_count_raw",
    "NAP/NB": "nap_nb_raw",
    "Betting Inducement?": "inducement_raw",
    "Update on Bet Success": "update_raw",
    "Other Notes": "other_notes_raw",
}
N_SOURCE_COLS = 10

# Label maps act on the stripped, lower-cased raw value. Anything not listed is
# flagged rather than guessed.
OUTCOME_MAP = {
    "win": "WIN", "won": "WIN", "wins": "WIN", "wiin": "WIN",
    "lose": "LOSS", "loss": "LOSS", "lost": "LOSS", "los": "LOSS",
    "void": "VOID",
    "n/a": "UNRESOLVED",
}
UPDATE_MAP = {"yes": "YES", "no": "NO", "partial": "PARTIAL"}
BET_TYPE_MAP = {
    "single": "Single",
    "double": "Double",
    "treble": "Treble",
    "accumulator": "Accumulator",
    "lucky 15": "Lucky 15",
    "single game multibet": "Single game multibet",
    "singe game multibet": "Single game multibet",
    "same game multibet": "Single game multibet",
    "single game multibet double": "Single game multibet double",
    "single game multibet treble": "Single game multibet treble",
    "single game multibet accumulator": "Single game multibet accumulator",
}

OUTPUT_COLUMNS = [
    "record_id", "account", "account_type", "source_sheet", "source_row",
    "bet_description", "promotion_date_raw", "promotion_date",
    "bet_type_raw", "bet_type", "decimal_odds_raw", "decimal_odds",
    "outcome_raw", "outcome", "update_raw", "update_status",
    "promotion_count_raw", "promotion_count",
    "eligible_settled", "explicit_update", "partial_or_explicit_update",
    "exclusion_reason", "quality_flags",
]

EXCLUSION_REASONS = {
    "VOID": "outcome VOID (stake returned)",
    "UNRESOLVED": "outcome N/A in source (not settled in study window)",
    "MISSING": "outcome blank in source",
    "AMBIGUOUS": "outcome lists mixed per-leg results",
    "UNKNOWN": "outcome label not recognised",
}

PILOT_EXPECTED = {
    "Football Tips": {"wins": 29, "losses": 96, "settled": 125, "upd_wins": 12, "upd_losses": 0,
                      "win_rate": 23.2, "upd_win_rate": 100.0},
    "FootyAccumulators": {"wins": 11, "losses": 86, "settled": 97, "upd_wins": 4, "upd_losses": 0,
                          "win_rate": 11.3, "upd_win_rate": 100.0},
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def slug(name):
    return "".join(ch for ch in name.lower() if ch.isalnum())


def raw_text(value):
    """Original cell value as text; blank stays blank."""
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.isoformat(sep=" ")
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def key(value):
    return "" if value is None else str(value).strip().lower()


def clean_outcome(value):
    k = key(value)
    if k == "":
        return "MISSING"
    if k in OUTCOME_MAP:
        return OUTCOME_MAP[k]
    parts = [p.strip() for p in k.replace(".", ",").split(",") if p.strip()]
    if len(parts) > 1 and all(p in OUTCOME_MAP for p in parts):
        return "AMBIGUOUS"
    return "UNKNOWN"


def clean_update(value):
    k = key(value)
    if k == "":
        return "MISSING"
    return UPDATE_MAP.get(k, "UNKNOWN")


def clean_bet_type(value):
    k = " ".join(key(value).split())
    if k == "":
        return None, "bet_type_missing"
    if k in BET_TYPE_MAP:
        return BET_TYPE_MAP[k], None
    return None, "bet_type_unrecognised"


def clean_odds(value):
    if isinstance(value, bool) or value is None:
        return None, "odds_missing"
    if isinstance(value, (int, float)):
        return (float(value), None) if value > 1 else (None, "odds_not_above_1")
    if "," in str(value):
        return None, "odds_multiple_values"
    return None, "odds_non_numeric"


def clean_date(value):
    if isinstance(value, datetime):
        return value.date().isoformat(), None
    if isinstance(value, date):
        return value.isoformat(), None
    return None, "date_missing" if value is None else "date_non_date"


def clean_count(value):
    if isinstance(value, bool) or value is None:
        return None, "promotion_count_missing"
    if isinstance(value, (int, float)) and value >= 1 and float(value).is_integer():
        return int(value), None
    return None, "promotion_count_invalid"


def read_sheet(ws):
    """Yield (excel_row, values) for each row with any content in columns A-J."""
    header = None
    for row in ws.iter_rows(max_col=N_SOURCE_COLS):
        cells = [c for c in row if getattr(c, "row", None) is not None]
        if not cells:
            continue
        excel_row = cells[0].row
        values = [c.value for c in row][:N_SOURCE_COLS]
        values += [None] * (N_SOURCE_COLS - len(values))
        if excel_row == 1:
            header = values
            continue
        if any(v not in (None, "") for v in values):
            yield header, excel_row, values


def is_recommendation(fields):
    """A recommendation row has a bet description plus at least one recorded bet field."""
    has_desc = key(fields["bet_description"]) != ""
    has_bet_field = any(fields[c] not in (None, "") for c in
                        ("promotion_date_raw", "bet_type_raw", "decimal_odds_raw", "outcome_raw"))
    return has_desc and has_bet_field


def load_records(wb):
    records, skipped = [], []
    for sheet, account_type in ACCOUNT_SHEETS.items():
        ws = wb[sheet]
        for header, excel_row, values in read_sheet(ws):
            names = [HEADER_MAP.get(key_h, None) for key_h in
                     [("" if h is None else str(h).strip()) for h in header]]
            missing = {"promotion_date_raw", "bet_description", "bet_type_raw", "decimal_odds_raw",
                       "outcome_raw", "promotion_count_raw", "update_raw"} - set(names)
            if missing:
                raise ValueError(f"{sheet}: headers not recognised for {sorted(missing)}")
            fields = dict(zip(names, values))
            if not is_recommendation(fields):
                skipped.append({"source_sheet": sheet, "source_row": excel_row,
                                "content": "; ".join(f"{n}={raw_text(v)}" for n, v in fields.items()
                                                      if v not in (None, ""))})
                continue
            records.append(build_record(sheet, account_type, excel_row, fields))
    return pd.DataFrame(records, columns=OUTPUT_COLUMNS), pd.DataFrame(skipped)


def build_record(sheet, account_type, excel_row, f):
    flags = []
    promotion_date, flag = clean_date(f["promotion_date_raw"])
    flags.append(flag)
    bet_type, flag = clean_bet_type(f["bet_type_raw"])
    flags.append(flag)
    odds, flag = clean_odds(f["decimal_odds_raw"])
    flags.append(flag)
    count, flag = clean_count(f["promotion_count_raw"])
    flags.append(flag)
    outcome = clean_outcome(f["outcome_raw"])
    update_status = clean_update(f["update_raw"])
    if update_status == "UNKNOWN":
        flags.append("update_label_unrecognised")
    if outcome == "UNKNOWN":
        flags.append("outcome_label_unrecognised")
    eligible = outcome in ("WIN", "LOSS")
    return {
        "record_id": f"{slug(sheet)}-r{excel_row}",
        "account": sheet,
        "account_type": account_type,
        "source_sheet": sheet,
        "source_row": excel_row,
        "bet_description": raw_text(f["bet_description"]),
        "promotion_date_raw": raw_text(f["promotion_date_raw"]),
        "promotion_date": promotion_date,
        "bet_type_raw": raw_text(f["bet_type_raw"]),
        "bet_type": bet_type,
        "decimal_odds_raw": raw_text(f["decimal_odds_raw"]),
        "decimal_odds": odds,
        "outcome_raw": raw_text(f["outcome_raw"]),
        "outcome": outcome,
        "update_raw": raw_text(f["update_raw"]),
        "update_status": update_status,
        "promotion_count_raw": raw_text(f["promotion_count_raw"]),
        "promotion_count": count,
        "eligible_settled": eligible,
        "explicit_update": update_status == "YES",
        "partial_or_explicit_update": update_status in ("YES", "PARTIAL"),
        "exclusion_reason": "" if eligible else EXCLUSION_REASONS[outcome],
        "quality_flags": ";".join(fl for fl in flags if fl),
    }


def flag_suspected_duplicates(df):
    """Flag, never drop, rows repeating date, description, type and odds within one account."""
    norm_desc = df["bet_description"].str.strip().str.lower()
    dup_key = df[["account", "promotion_date_raw", "bet_type_raw", "decimal_odds_raw"]].assign(d=norm_desc)
    dup = dup_key.duplicated(keep=False)
    df.loc[dup, "quality_flags"] = df.loc[dup, "quality_flags"].map(
        lambda s: ";".join(x for x in (s, "suspected_duplicate_review") if x))
    return int(dup.sum())


def pct(num, den):
    return round(100.0 * num / den, 2) if den else None


def account_summary(df):
    rows = []
    for sheet, account_type in ACCOUNT_SHEETS.items():
        a = df[df["account"] == sheet]
        s = a[a["eligible_settled"]]
        wins = int((s["outcome"] == "WIN").sum())
        losses = int((s["outcome"] == "LOSS").sum())
        settled = wins + losses
        uw = int(((s["outcome"] == "WIN") & s["explicit_update"]).sum())
        ul = int(((s["outcome"] == "LOSS") & s["explicit_update"]).sum())
        pw = int(((s["outcome"] == "WIN") & s["partial_or_explicit_update"]).sum())
        pl = int(((s["outcome"] == "LOSS") & s["partial_or_explicit_update"]).sum())
        row = {
            "account": sheet,
            "account_type": account_type,
            "total_rows": len(a),
            "settled": settled,
            "settled_wins": wins,
            "settled_losses": losses,
            "excluded_total": int((~a["eligible_settled"]).sum()),
            "excluded_void": int((a["outcome"] == "VOID").sum()),
            "excluded_unresolved": int((a["outcome"] == "UNRESOLVED").sum()),
            "excluded_missing_outcome": int((a["outcome"] == "MISSING").sum()),
            "excluded_ambiguous": int((a["outcome"] == "AMBIGUOUS").sum()),
            "excluded_unknown": int((a["outcome"] == "UNKNOWN").sum()),
            "explicit_updated_wins": uw,
            "explicit_updated_losses": ul,
            "explicit_updated_total": uw + ul,
            "partial_updated_wins": pw - uw,
            "partial_updated_losses": pl - ul,
            "update_status_missing_settled": int((s["update_status"] == "MISSING").sum()),
            "update_status_no_settled": int((s["update_status"] == "NO").sum()),
            "update_status_unknown_settled": int((s["update_status"] == "UNKNOWN").sum()),
            "settled_with_valid_odds": int(s["decimal_odds"].notna().sum()),
            "settled_win_rate_pct": pct(wins, settled),
            "explicit_update_win_rate_pct": pct(uw, uw + ul),
            "partial_or_explicit_win_rate_pct": pct(pw, pw + pl),
            "explicit_coverage_pct": pct(uw + ul, settled),
            "explicit_update_rate_wins_pct": pct(uw, wins),
            "explicit_update_rate_losses_pct": pct(ul, losses),
        }
        wr, ur = row["settled_win_rate_pct"], row["explicit_update_win_rate_pct"]
        row["win_rate_difference_pp"] = round(ur - wr, 2) if wr is not None and ur is not None else None
        rate_cols = [c for c in row if c.endswith("_pct") or c.endswith("_pp")]
        row["undefined_rates"] = ";".join(c for c in rate_cols if row[c] is None)
        rows.append(row)
    return pd.DataFrame(rows)


def write_outputs(df, summary):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    settled = df[df["eligible_settled"]]
    explicit = settled[settled["explicit_update"]]
    outputs = {
        "all_picks.csv": df,
        "settled_picks.csv": settled,
        "explicit_updates.csv": explicit,
        "account_summary.csv": summary,
    }
    for name, frame in outputs.items():
        frame.to_csv(OUT_DIR / name, index=False, lineterminator="\n")
    manifest = "".join(f"{sha256(OUT_DIR / name)}  {name}\n" for name in outputs)
    (OUT_DIR / "MANIFEST.sha256").write_text(manifest)
    return settled, explicit


def validate(wb, df, settled, explicit, summary, skipped):
    results = []

    def check(name, ok, detail=""):
        results.append(ok)
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))

    check("Raw workbook checksum matches recorded SHA-256", sha256(RAW_PATH) == RAW_SHA256)
    sheets = set(wb.sheetnames)
    check("All 10 account worksheets present and represented",
          set(ACCOUNT_SHEETS) <= sheets and set(df["source_sheet"]) == set(ACCOUNT_SHEETS))
    unexpected = sheets - set(ACCOUNT_SHEETS) - set(NON_ACCOUNT_SHEETS)
    check("No unexpected worksheets", not unexpected, ", ".join(sorted(unexpected)))

    for account, exp in PILOT_EXPECTED.items():
        r = summary.set_index("account").loc[account]
        got = {"wins": r.settled_wins, "losses": r.settled_losses, "settled": r.settled,
               "upd_wins": r.explicit_updated_wins, "upd_losses": r.explicit_updated_losses,
               "win_rate": round(r.settled_win_rate_pct, 1),
               "upd_win_rate": round(r.explicit_update_win_rate_pct, 1)}
        check(f"Pilot counts reproduced: {account}", got == exp,
              ", ".join(f"{k}={got[k]}" for k in exp))

    check("record_id values are unique", df["record_id"].is_unique)
    expected_ids = df["source_sheet"].map(slug) + "-r" + df["source_row"].astype(str)
    check("record_id traces to source sheet and Excel row", (df["record_id"] == expected_ids).all())
    check("Recommendation rows = settled + excluded",
          len(df) == int(df["eligible_settled"].sum()) + int((df["exclusion_reason"] != "").sum()),
          f"{len(df)} = {int(df['eligible_settled'].sum())} + {int((df['exclusion_reason'] != '').sum())}")
    check("Explicit updates are a subset of settled picks",
          set(explicit["record_id"]) <= set(settled["record_id"])
          and explicit["eligible_settled"].all() and (explicit["update_status"] == "YES").all())
    check("Wins + losses = settled for every account",
          (summary["settled_wins"] + summary["settled_losses"] == summary["settled"]).all())
    check("Update counts never exceed outcome counts",
          ((summary["explicit_updated_wins"] <= summary["settled_wins"])
           & (summary["explicit_updated_losses"] <= summary["settled_losses"])
           & (summary["explicit_updated_wins"] + summary["partial_updated_wins"] <= summary["settled_wins"])
           & (summary["explicit_updated_losses"] + summary["partial_updated_losses"] <= summary["settled_losses"])).all())
    rate_cols = [c for c in summary.columns if c.endswith("_pct") or c.endswith("_pp")]
    undefined_ok = all(
        (summary.at[i, c] is None or pd.isna(summary.at[i, c])) == (c in summary.at[i, "undefined_rates"].split(";"))
        for i in summary.index for c in rate_cols)
    check("Undefined rates are blank and listed, never 0", undefined_ok)
    check("Every excluded row has a reason",
          (df.loc[~df["eligible_settled"], "exclusion_reason"] != "").all()
          and (df.loc[df["eligible_settled"], "exclusion_reason"] == "").all())

    print("\nUnrecognised labels flagged for review (not failures):")
    for col, mask in (("outcome_raw", df["outcome"] == "UNKNOWN"),
                      ("update_raw", df["update_status"] == "UNKNOWN"),
                      ("bet_type_raw", df["quality_flags"].str.contains("bet_type_unrecognised"))):
        print(f"  {col}: {dict(Counter(df.loc[mask, col])) or 'none'}")
    flags = Counter(f for s in df["quality_flags"] if s for f in s.split(";"))
    print("Quality flag counts:", dict(sorted(flags.items())))
    print("Outcome codes:", dict(Counter(df["outcome"])))
    print("Update codes:", dict(Counter(df["update_status"])))
    print(f"Skipped non-recommendation rows: {len(skipped)}")
    for _, s in skipped.iterrows():
        print(f"  {s.source_sheet} row {s.source_row}: {s.content}")
    return all(results)


def main():
    wb = openpyxl.load_workbook(RAW_PATH, read_only=True, data_only=True)
    df, skipped = load_records(wb)
    n_dup = flag_suspected_duplicates(df)
    df = df.sort_values(["account", "source_row"], key=lambda c: c.map(
        list(ACCOUNT_SHEETS).index) if c.name == "account" else c).reset_index(drop=True)
    summary = account_summary(df)
    settled, explicit = write_outputs(df, summary)
    print(f"Recommendation rows: {len(df)} | settled: {len(settled)} | explicit updates: {len(explicit)}"
          f" | suspected duplicates flagged: {n_dup}\n")
    ok = validate(wb, df, settled, explicit, summary, skipped)
    print("\nAll validation checks passed." if ok else "\nSome validation checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
