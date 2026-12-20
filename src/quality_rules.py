"""Flag data quality issues and write an issue log.

Issues are logged, not silently fixed: a person decides whether to correct
the copy, ask the visitor, approve as is, or redo the visit. Every entry
starts with status "open".
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "synthetic" / "survey_clean.csv"
LOG = ROOT / "reports" / "issue_log.csv"

MIN_MINUTES, MAX_MINUTES = 15, 240
MAX_PLAUSIBLE_FEE = 20_000  # above this, a missing decimal separator is likely


def rules(df: pd.DataFrame) -> list[tuple[str, pd.Series, str]]:
    """Return (category, boolean mask, description) for each rule."""
    return [
        ("contradiction", ~df["had_tour"] & df["tour_rating"].notna(),
         "Tour rated, but visitor answered there was no tour"),
        ("chronology", df["scheduled_on"] > df["visit_date"],
         "Scheduling date is after the visit date"),
        ("visit_duration", ~df["duration_min"].between(MIN_MINUTES, MAX_MINUTES),
         f"Visit shorter than {MIN_MINUTES} or longer than {MAX_MINUTES} minutes"),
        ("values", df["monthly_fee"] > MAX_PLAUSIBLE_FEE,
         "Monthly fee looks like a typing error (outlier)"),
        ("values", df["monthly_fee"].isna(),
         "Monthly fee missing or not numeric"),
        ("values", df["enrollment_fee"].round(0) == df["monthly_fee"].round(0),
         "Enrollment fee equals monthly fee: confirm it is not a copy"),
        ("evasive_text", df["observations"].isna(),
         "Observation field empty or placeholder"),
    ]


def build_log(df: pd.DataFrame) -> pd.DataFrame:
    entries = []
    for category, mask, description in rules(df):
        for rid in df.loc[mask.fillna(False), "response_id"]:
            entries.append({"response_id": rid, "category": category,
                            "description": description, "status": "open"})
    return pd.DataFrame(entries)


def main() -> None:
    df = pd.read_csv(CLEAN, parse_dates=["scheduled_on", "visit_date"])
    log = build_log(df)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    log.to_csv(LOG, index=False)
    print(f"{len(log)} issues in {log['response_id'].nunique()} of {len(df)} responses -> {LOG}")
    print(log["category"].value_counts().to_string())


if __name__ == "__main__":
    main()
