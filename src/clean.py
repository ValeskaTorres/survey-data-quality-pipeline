"""Profile and standardize the raw survey export.

Each column gets one explicit rule, so every transformation can be
explained and audited. Raw data is never overwritten: output goes to
data/synthetic/survey_clean.csv and a profile to reports/profile.md.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "synthetic" / "survey_raw.csv"
CLEAN = ROOT / "data" / "synthetic" / "survey_clean.csv"
PROFILE = ROOT / "reports" / "profile.md"

PRICE_COLS = ["monthly_fee", "enrollment_fee", "materials_fee"]
PLACEHOLDERS = {"", "-", "nao", "0", "nada", "n/a", "?", "nao sei", "nao informaram"}

# Canonical lookup: normalized spelling -> standard value.
TEACHING_SYSTEM_MAP = {
    "sistema alfa": "Sistema Alfa", "sist. alfa": "Sistema Alfa", "alfa": "Sistema Alfa",
    "sistema beta": "Sistema Beta", "sist beta": "Sistema Beta", "beta": "Sistema Beta",
    "metodo proprio": "Método próprio", "proprio": "Método próprio", "propria": "Método próprio",
}


def normalize(text: object) -> str:
    """Lowercase, strip accents and extra spaces."""
    if pd.isna(text):
        return ""
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", text).strip().lower()


def parse_price(value: object) -> float | None:
    """Turn '1.234,56', 'R$ 1.234,56', '1234 reais' or '1234.56' into a float."""
    text = normalize(value)
    if text in PLACEHOLDERS:
        return None
    text = text.replace("r$", "").replace("reais", "").strip()
    if "," in text:  # Brazilian format: dot = thousands, comma = decimals
        text = text.replace(".", "").replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return None


def profile(df: pd.DataFrame) -> str:
    lines = ["# Data profile (raw)", "", f"Rows: {len(df)}", "",
             "| Column | Non-empty | Distinct | Numeric-parsable |", "|---|---|---|---|"]
    for col in df.columns:
        values = df[col].astype(str).map(normalize)
        # Yes/no columns: "nao" is a valid answer, not a placeholder.
        empty = {""} if col == "had_tour" else PLACEHOLDERS
        non_empty = (~values.isin(empty)).mean()
        numeric = df[col].map(parse_price).notna().mean() if col in PRICE_COLS else None
        lines.append(f"| {col} | {non_empty:.0%} | {df[col].nunique()} | "
                     f"{'' if numeric is None else f'{numeric:.0%}'} |")
    return "\n".join(lines) + "\n"


def clean(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    # Rule: split "School name - City/UF" into three columns.
    parts = out["school"].str.extract(r"^(?P<school_name>.+?) - (?P<city>.+)/(?P<state>[A-Z]{2})$")
    out = pd.concat([out.drop(columns="school"), parts], axis=1)
    # Rule: prices to numbers; placeholders become null, not zero.
    for col in PRICE_COLS:
        out[col] = out[col].map(parse_price)
    # Rule: map every spelling to one standard category.
    out["teaching_system"] = (out["teaching_system"].map(normalize)
                              .map(TEACHING_SYSTEM_MAP).fillna("Não informado"))
    # Rule: placeholder observations become null so they are not counted as content.
    obs = out["observations"].map(normalize)
    out["observations"] = out["observations"].where(~obs.isin(PLACEHOLDERS))
    # Rule: typed dates and a derived duration in minutes.
    for col in ["scheduled_on", "visit_date"]:
        out[col] = pd.to_datetime(out[col])
    start = pd.to_datetime(out["visit_date"].dt.strftime("%Y-%m-%d ") + out["visit_start"])
    end = pd.to_datetime(out["visit_date"].dt.strftime("%Y-%m-%d ") + out["visit_end"])
    out["duration_min"] = ((end - start).dt.total_seconds() / 60).astype(int)
    out["had_tour"] = out["had_tour"].eq("Sim")
    out["tour_rating"] = pd.to_numeric(out["tour_rating"], errors="coerce")
    return out


def main() -> None:
    raw = pd.read_csv(RAW, dtype=str, keep_default_na=False)
    PROFILE.parent.mkdir(parents=True, exist_ok=True)
    PROFILE.write_text(profile(raw), encoding="utf-8")
    cleaned = clean(raw)
    cleaned.to_csv(CLEAN, index=False)
    print(f"Profile -> {PROFILE}\nClean data ({len(cleaned)} rows) -> {CLEAN}")


if __name__ == "__main__":
    main()
