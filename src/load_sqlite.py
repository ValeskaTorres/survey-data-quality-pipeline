"""Load the clean data into a SQLite star schema and run sample queries."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "synthetic" / "survey_clean.csv"
LOG = ROOT / "reports" / "issue_log.csv"
DB = ROOT / "data" / "synthetic" / "survey.db"
SCHEMA = ROOT / "sql" / "star_schema.sql"
QUERIES = ROOT / "sql" / "analysis_queries.sql"


def dimension(df: pd.DataFrame, cols: list[str], key: str) -> pd.DataFrame:
    dim = df[cols].drop_duplicates().sort_values(cols).reset_index(drop=True)
    dim.insert(0, key, dim.index + 1)
    return dim


def main() -> None:
    df = pd.read_csv(CLEAN, parse_dates=["visit_date"])
    issues = pd.read_csv(LOG).groupby("response_id").size().rename("open_issues")
    df = df.join(issues, on="response_id").fillna({"open_issues": 0})

    dims = {
        "dim_school": dimension(df, ["school_name", "city", "state"], "school_key"),
        "dim_visitor": dimension(df, ["visitor_id"], "visitor_key"),
        "dim_grade": dimension(df, ["grade_level", "shift"], "grade_key"),
        "dim_teaching_system": dimension(df, ["teaching_system"], "system_key"),
    }
    dates = pd.DataFrame({"full_date": df["visit_date"].drop_duplicates().sort_values()})
    dims["dim_date"] = pd.DataFrame({
        "date_key": dates["full_date"].dt.strftime("%Y%m%d").astype(int),
        "full_date": dates["full_date"].dt.strftime("%Y-%m-%d"),
        "year": dates["full_date"].dt.year,
        "month": dates["full_date"].dt.month,
        "weekday": (dates["full_date"].dt.dayofweek + 1) % 7,
    })

    fact = df.copy()
    for name, dim in dims.items():
        if name != "dim_date":
            fact = fact.merge(dim, how="left")
    fact["visit_date_key"] = fact["visit_date"].dt.strftime("%Y%m%d").astype(int)
    fact["had_tour"] = fact["had_tour"].astype(int)
    fact = fact[["response_id", "school_key", "visitor_key", "visit_date_key", "grade_key",
                 "system_key", "monthly_fee", "enrollment_fee", "materials_fee",
                 "duration_min", "had_tour", "tour_rating", "open_issues"]]

    with sqlite3.connect(DB) as con:
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        for name, dim in dims.items():
            dim.to_sql(name, con, if_exists="append", index=False)
        fact.to_sql("fact_visit", con, if_exists="append", index=False)
        print(f"Loaded {len(fact)} facts into {DB}\n")
        for block in QUERIES.read_text(encoding="utf-8").split(";"):
            sql = block.strip()
            if not sql:
                continue
            title = sql.splitlines()[0].lstrip("- ")
            print(f"== {title}")
            print(pd.read_sql_query(sql, con).to_string(index=False), "\n")


if __name__ == "__main__":
    main()
