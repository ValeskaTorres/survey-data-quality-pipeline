"""Generate a synthetic mystery-shopper survey dataset.

The schema follows a typical mystery-shopper field survey (school visits),
but every school, visitor and value here is invented. The generator injects
common data quality problems: free-text prices,
inconsistent category spellings, placeholder answers, outliers and
contradictions between answers.

Usage:
    python src/generate_synthetic_data.py [--rows 400] [--seed 42]
"""
from __future__ import annotations

import argparse
import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "synthetic" / "survey_raw.csv"

REGIONS = {"SP": ["São Paulo", "Campinas"], "RJ": ["Rio de Janeiro", "Niterói"],
           "MG": ["Belo Horizonte"], "PR": ["Curitiba"], "RS": ["Porto Alegre"]}
GRADES = ["Educação Infantil", "Anos Iniciais", "Anos Finais", "Ensino Médio"]
SHIFTS = ["Manhã", "Tarde", "Integral"]

# One canonical value, many ways people type it.
TEACHING_SYSTEMS = {
    "Sistema Alfa": ["Sistema Alfa", "sistema alfa", "SIST. ALFA", "Alfa", "alfa "],
    "Sistema Beta": ["Sistema Beta", "Beta", "sist beta", "BETA"],
    "Método próprio": ["Método próprio", "metodo proprio", "Próprio", "própria"],
    "Não informado": ["-", "não sei", "N/A", ""],
}
PLACEHOLDERS = ["-", "não", "0", "nada", ""]


def messy_price(value: float, rng: random.Random) -> str:
    """Return a price in one of the formats visitors actually typed."""
    roll = rng.random()
    if roll < 0.40:
        return f"{value:.2f}"
    if roll < 0.60:
        return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if roll < 0.70:
        return f"{int(value)} reais"
    if roll < 0.78:
        return rng.choice(["-", "não informaram", "0", "?"])
    if roll < 0.82:
        return f"{value * 100:.0f}"  # missing decimal separator -> outlier
    return str(int(value))


def make_schools(n: int, rng: random.Random) -> list[dict]:
    schools = []
    for i in range(1, n + 1):
        state = rng.choice(list(REGIONS))
        schools.append({
            "school_id": f"S{i:03d}",
            "school_name": f"Escola Fictícia {i:03d}",
            "state": state,
            "city": rng.choice(REGIONS[state]),
            "base_fee": rng.randint(15, 70) * 100.0,
        })
    return schools


def generate(rows: int, seed: int) -> pd.DataFrame:
    rng = random.Random(seed)
    schools = make_schools(max(20, rows // 2), rng)
    visitors = [f"V{i:02d}" for i in range(1, 16)]
    start = datetime(2026, 6, 1)
    records = []

    for rid in range(1, rows + 1):
        school = rng.choice(schools)
        fee = school["base_fee"] * rng.uniform(0.9, 1.1)
        visit_day = start + timedelta(days=rng.randint(0, 120))
        scheduled = visit_day - timedelta(days=rng.randint(1, 15))
        if rng.random() < 0.06:  # chronology error: scheduled after the visit
            scheduled = visit_day + timedelta(days=rng.randint(1, 5))
        begin = visit_day.replace(hour=rng.randint(8, 16), minute=rng.choice([0, 15, 30, 45]))
        minutes = rng.randint(30, 120)
        if rng.random() < 0.05:  # impossible duration
            minutes = rng.choice([3, 5, 400])
        had_tour = rng.random() > 0.15
        tour_rating = rng.randint(1, 5) if had_tour else ""
        if not had_tour and rng.random() < 0.3:  # contradiction
            tour_rating = rng.randint(3, 5)
        enrollment = fee if rng.random() < 0.15 else fee * rng.uniform(0.5, 1.2)
        canonical = rng.choice(list(TEACHING_SYSTEMS))

        records.append({
            "response_id": f"R{rid:04d}",
            "submitted_at": (visit_day + timedelta(days=rng.randint(0, 6))).isoformat(),
            "visitor_id": rng.choice(visitors),
            "school": f"{school['school_name']} - {school['city']}/{school['state']}",
            "grade_level": rng.choice(GRADES),
            "shift": rng.choice(SHIFTS),
            "scheduled_on": scheduled.date().isoformat(),
            "visit_date": visit_day.date().isoformat(),
            "visit_start": begin.strftime("%H:%M"),
            "visit_end": (begin + timedelta(minutes=minutes)).strftime("%H:%M"),
            "teaching_system": rng.choice(TEACHING_SYSTEMS[canonical]),
            "monthly_fee": messy_price(fee, rng),
            "enrollment_fee": messy_price(enrollment, rng),
            "materials_fee": messy_price(fee * rng.uniform(1.5, 4), rng),
            "had_tour": "Sim" if had_tour else "Não",
            "tour_rating": tour_rating,
            "observations": rng.choice(PLACEHOLDERS) if rng.random() < 0.5
            else rng.choice(["Recepção cordial.", "Esperou 20 min na portaria.",
                             "Coordenadora apresentou o projeto pedagógico.",
                             "Não mostraram o refeitório."]),
        })
    return pd.DataFrame(records)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rows", type=int, default=400)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    df = generate(args.rows, args.seed)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Wrote {len(df)} rows to {OUT}")


if __name__ == "__main__":
    main()
