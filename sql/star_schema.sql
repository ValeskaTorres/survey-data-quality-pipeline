-- Star schema for the visit survey (SQLite).
-- One fact row per visit response; descriptive attributes live in dimensions.

DROP TABLE IF EXISTS fact_visit;
DROP TABLE IF EXISTS dim_school;
DROP TABLE IF EXISTS dim_visitor;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_grade;
DROP TABLE IF EXISTS dim_teaching_system;

CREATE TABLE dim_school (
    school_key   INTEGER PRIMARY KEY,
    school_name  TEXT NOT NULL,
    city         TEXT NOT NULL,
    state        TEXT NOT NULL,
    UNIQUE (school_name, city, state)
);

CREATE TABLE dim_visitor (
    visitor_key  INTEGER PRIMARY KEY,
    visitor_id   TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_date (
    date_key     INTEGER PRIMARY KEY,   -- YYYYMMDD
    full_date    TEXT NOT NULL,
    year         INTEGER NOT NULL,
    month        INTEGER NOT NULL,
    weekday      INTEGER NOT NULL       -- 0 = Sunday
);

CREATE TABLE dim_grade (
    grade_key    INTEGER PRIMARY KEY,
    grade_level  TEXT NOT NULL,
    shift        TEXT NOT NULL,
    UNIQUE (grade_level, shift)
);

CREATE TABLE dim_teaching_system (
    system_key       INTEGER PRIMARY KEY,
    teaching_system  TEXT NOT NULL UNIQUE
);

CREATE TABLE fact_visit (
    response_id     TEXT PRIMARY KEY,
    school_key      INTEGER NOT NULL REFERENCES dim_school,
    visitor_key     INTEGER NOT NULL REFERENCES dim_visitor,
    visit_date_key  INTEGER NOT NULL REFERENCES dim_date,
    grade_key       INTEGER NOT NULL REFERENCES dim_grade,
    system_key      INTEGER NOT NULL REFERENCES dim_teaching_system,
    monthly_fee     REAL,
    enrollment_fee  REAL,
    materials_fee   REAL,
    duration_min    INTEGER,
    had_tour        INTEGER NOT NULL,   -- 0/1
    tour_rating     INTEGER,
    open_issues     INTEGER NOT NULL DEFAULT 0
);
