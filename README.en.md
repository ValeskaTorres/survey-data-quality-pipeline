# Survey Data Quality Pipeline

[Português](README.md) · **English**

Audit, clean and model field-survey data so it can feed client reports.

> **All data in this repository is synthetic**, created from scratch by
> `src/generate_synthetic_data.py`. No school, person or price is real.

## Problem

Mystery-shopper field surveys, where visitors fill in a long form after each visit,
often arrive with problems that block analysis:

- prices typed in many ways (`"R$ 2.500,00"`, `"2500 reais"`, `"-"`)
- the same category spelled many different ways
- free-text fields filled with `"-"`, `"no"` or `"0"`
- answers that contradict each other (a tour is rated, but "no tour" is ticked)

This project shows a pipeline to audit, clean and model this kind of dataset.

## Data

| File | Description |
|---|---|
| `data/synthetic/survey_raw.csv` | 400 synthetic responses with the same kinds of errors |
| `data/synthetic/survey_clean.csv` | Output of `clean.py` |
| `reports/profile.md` | Column profile of the raw data |
| `reports/issue_log.csv` | One row per quality issue, with category and status |

## Tools

Python (pandas) · SQL (SQLite)

## Method

```
raw CSV ──► profile ──► standardize ──► quality rules ──► issue log
                              │                               │
                              └────────► star schema (SQLite) ◄┘
```

1. **Profile** (`clean.py`): non-empty share, distinct values and numeric share per column.
2. **Standardize** (`clean.py`): one explicit rule per column. Split school and city,
   parse Brazilian price formats, map spellings to one category, turn placeholders
   into nulls (not zeros), derive visit duration.
3. **Quality rules** (`quality_rules.py`): contradiction, chronology, visit duration,
   price outliers, missing prices, enrollment equal to monthly fee, evasive text.
4. **Issue log**: every flag starts as `open`. A person decides to fix the copy,
   ask the visitor, approve or redo the visit. Nothing is silently corrected.
5. **Model** (`sql/star_schema.sql`): one fact table (visit) and five dimensions
   (school, visitor, date, grade, teaching system).
6. **Analyze** (`sql/analysis_queries.sql`): fees by state using only clean rows,
   visitors who need feedback, tour rate by teaching system.

## Results

On the synthetic data, the pipeline flags ~350 issues in ~265 of 400 responses,
separates what can be fixed from what needs human review, and loads a star schema
ready for SQL queries.

## Run it

```bash
pip install -r requirements.txt
./run_pipeline.sh
```

## What I learned

I learned that cleaning data is, above all, making explicit decisions: every column needs a rule someone else can read and repeat. I also learned to separate what can be fixed automatically from what needs human review, logging each issue instead of deleting it. My Library Science background helped: standardizing categories is a lot like building a controlled vocabulary.
