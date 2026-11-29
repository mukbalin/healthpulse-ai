"""Turn one flat CSV (one row per region per quarter) into the five tables the engine expects.

Pure pandas. No Streamlit, so it can be tested on its own.
"""
from __future__ import annotations

import os
import tempfile

import pandas as pd

# column -> (description, required)
SCHEMA = {
    "region": ("Name of the health region or system", True),
    "country": ("Country name", True),
    "date": ("First day of the quarter, e.g. 2023-01-01", True),
    "icu_occupancy_pct": ("ICU beds in use, 0-100", True),
    "beds_per_1000": ("Hospital beds per 1,000 people", True),
    "ed_4hr_pct": ("Emergency patients seen within 4 hours, 0-100", True),
    "elective_wait_weeks": ("Average planned-care wait in weeks", True),
    "health_spend_per_capita_usd": ("Health spending per person, USD", True),
    "doctors_per_1000": ("Doctors per 1,000 people", True),
    "nurses_per_1000": ("Nurses per 1,000 people", True),
    "vacancy_rate_pct": ("Staff vacancy rate, 0-100", True),
    "burnout_index": ("Staff burnout index, 0-100", True),
    "population_thousands": ("Population in thousands", False),
    "income_group": ("Income group of the country", False),
    "who_region": ("WHO region", False),
    "healthcare_model": ("How care is funded", False),
    "area_type": ("Urban or Rural", False),
    "is_eu_member": ("True or False", False),
    "avg_length_of_stay_days": ("Average stay in days", False),
    "respiratory_illness_pct": ("Respiratory illness, %", False),
    "cardiovascular_prevalence_pct": ("Cardiovascular prevalence, %", False),
    "diabetes_prevalence_pct": ("Diabetes prevalence, %", False),
    "cancer_incidence_per_100k": ("Cancer incidence per 100,000", False),
}
REQUIRED = [c for c, (_, req) in SCHEMA.items() if req]
NUMERIC = [c for c in SCHEMA if c not in
           ("region", "country", "date", "income_group", "who_region", "healthcare_model",
            "area_type", "is_eu_member")]
PERCENT = ["icu_occupancy_pct", "ed_4hr_pct", "vacancy_rate_pct", "burnout_index"]
DEFAULTS = {
    "population_thousands": 1000.0, "income_group": "Not specified", "who_region": "Not specified",
    "healthcare_model": "Not specified", "area_type": "Not specified", "is_eu_member": False,
    "avg_length_of_stay_days": float("nan"), "respiratory_illness_pct": float("nan"),
    "cardiovascular_prevalence_pct": float("nan"), "diabetes_prevalence_pct": float("nan"),
    "cancer_incidence_per_100k": float("nan"),
}
MAX_ROWS = 50_000


def phase_for_year(year: int) -> str:
    """Same year bands the HealthPulse demo data uses."""
    if year <= 2019:
        return "Pre-Pandemic"
    if year <= 2021:
        return "Acute Pandemic"
    if year == 2022:
        return "Recovery"
    return "Post-Pandemic"


def template_csv() -> str:
    cols = list(SCHEMA)
    ex = ["Region A", "Country X", "2023-01-01", 78, 2.6, 82, 11.5, 3200, 2.9, 7.5, 9.0, 48,
          1500, "High income", "Europe", "Beveridge", "Urban", False, 6.1, 8.0, 6.0, 5.5, 280]
    return ",".join(cols) + "\n" + ",".join(str(v) for v in ex) + "\n"


def validate(df: pd.DataFrame) -> tuple[pd.DataFrame | None, list[str], list[str]]:
    """Return (clean frame or None, blocking errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    if len(df) > MAX_ROWS:
        errors.append(f"File has {len(df):,} rows; the limit is {MAX_ROWS:,}.")
        return None, errors, warnings
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        errors.append("Missing required columns: " + ", ".join(missing) + ".")
        return None, errors, warnings

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for c in NUMERIC:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    before = len(df)
    df = df.dropna(subset=REQUIRED)
    if before - len(df):
        warnings.append(f"Dropped {before - len(df):,} of {before:,} rows with missing or unreadable required values.")
    if df.empty:
        errors.append("No usable rows after removing missing values.")
        return None, errors, warnings

    for c in PERCENT:
        if ((df[c] < 0) | (df[c] > 100)).any():
            errors.append(f"{c} must be between 0 and 100.")
    for c in ["beds_per_1000", "elective_wait_weeks", "health_spend_per_capita_usd",
              "doctors_per_1000", "nurses_per_1000"]:
        if (df[c] < 0).any():
            errors.append(f"{c} must not be negative.")
    if errors:
        return None, errors, warnings

    for c, v in DEFAULTS.items():
        if c not in df.columns:
            df[c] = v
        else:
            df[c] = df[c].fillna(v) if not (isinstance(v, float) and v != v) else df[c]
    df["is_eu_member"] = df["is_eu_member"].astype(str).str.lower().isin(["true", "1", "yes"])
    df["year"] = df["date"].dt.year
    df["pandemic_phase"] = df["year"].map(phase_for_year)

    phases = set(df["pandemic_phase"])
    for needed, hint in [("Pre-Pandemic", "2019 or earlier"), ("Acute Pandemic", "2020-2021"),
                         ("Post-Pandemic", "2023 or later")]:
        if needed not in phases:
            errors.append(f"The pandemic-recovery view needs rows from {hint}. None found.")
    if not (df["year"] <= 2022).any() or not (df["year"] >= 2023).any():
        errors.append("The wait model trains on 2022 or earlier and tests on 2023 or later, so both are needed.")
    if df["region"].nunique() < 10:
        errors.append(f"Found {df['region'].nunique()} regions; at least 10 are needed for meaningful scores.")
    dup = df.duplicated(["region", "date"]).sum()
    if dup:
        warnings.append(f"{dup:,} duplicate region-and-date rows; the first of each is kept.")
        df = df.drop_duplicates(["region", "date"])
    if errors:
        return None, errors, warnings
    if df["region"].nunique() < 30:
        warnings.append("Fewer than 30 regions: scores and the wait model will be rough.")
    warnings.append("Strain scores are relative to the regions you uploaded, not to any national or clinical standard.")
    return df.reset_index(drop=True), errors, warnings


def build_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    countries = df[["country", "who_region", "income_group", "is_eu_member", "healthcare_model"]] \
        .drop_duplicates("country").reset_index(drop=True)
    countries.insert(0, "country_id", range(1, len(countries) + 1))
    countries = countries.rename(columns={"country": "country_name"})
    cid = dict(zip(countries["country_name"], countries["country_id"]))

    dates = df[["date"]].drop_duplicates().sort_values("date").reset_index(drop=True)
    dates["date_id"] = range(1, len(dates) + 1)
    dates["year"] = dates["date"].dt.year
    dates["quarter"] = dates["date"].dt.quarter
    dates["quarter_start_date"] = dates["date"].dt.strftime("%Y-%m-%d")
    dates["pandemic_phase"] = dates["year"].map(phase_for_year)
    did = dict(zip(dates["date"], dates["date_id"]))

    # one country per region (first seen)
    reg = df.sort_values("date").drop_duplicates("region")[["region", "country", "area_type", "population_thousands"]]
    reg = reg.reset_index(drop=True)
    reg.insert(0, "system_id", range(1, len(reg) + 1))
    reg["country_id"] = reg["country"].map(cid)
    systems = reg.rename(columns={"region": "system_name"})[
        ["system_id", "system_name", "country_id", "area_type", "population_thousands"]]
    sid = dict(zip(reg["region"], reg["system_id"]))

    work = df.assign(survey_year=df["year"]).groupby(["region", "survey_year"], as_index=False)[
        ["doctors_per_1000", "nurses_per_1000", "vacancy_rate_pct", "burnout_index"]].mean()
    work["system_id"] = work["region"].map(sid)
    workforce = work[["system_id", "survey_year", "doctors_per_1000", "nurses_per_1000",
                      "vacancy_rate_pct", "burnout_index"]]

    fact = df.copy()
    fact["system_id"] = fact["region"].map(sid)
    fact["date_id"] = fact["date"].map(did)
    fact["country_id"] = fact["country"].map(cid)
    cols = ["system_id", "date_id", "country_id", "icu_occupancy_pct", "beds_per_1000", "ed_4hr_pct",
            "elective_wait_weeks", "health_spend_per_capita_usd", "avg_length_of_stay_days",
            "respiratory_illness_pct", "cardiovascular_prevalence_pct", "diabetes_prevalence_pct",
            "cancer_incidence_per_100k"]
    return {
        "country": countries,
        "date": dates[["date_id", "year", "quarter", "quarter_start_date", "pandemic_phase"]],
        "health_system": systems,
        "workforce": workforce,
        "fact_health_performance": fact[cols],
    }


def write_tables(tables: dict[str, pd.DataFrame]) -> str:
    folder = tempfile.mkdtemp(prefix="healthpulse_user_")
    for name, frame in tables.items():
        frame.to_csv(os.path.join(folder, f"{name}.csv"), index=False)
    # engine.resolve_data_dir looks for country.csv; health_system.csv is the engine's name
    return folder


def flatten_demo(folder: str) -> pd.DataFrame:
    """Rebuild the flat format from the five demo tables (used for the template and tests)."""
    c = pd.read_csv(f"{folder}/country.csv"); d = pd.read_csv(f"{folder}/date.csv")
    s = pd.read_csv(f"{folder}/health_system.csv"); w = pd.read_csv(f"{folder}/workforce.csv")
    f = pd.read_csv(f"{folder}/fact_health_performance.csv")
    m = (f.merge(d, on="date_id").merge(c, on="country_id").merge(s, on=["system_id", "country_id"])
         .merge(w, left_on=["system_id", "year"], right_on=["system_id", "survey_year"]))
    m = m.rename(columns={"system_name": "region", "country_name": "country", "quarter_start_date": "date"})
    return m[[c for c in SCHEMA if c in m.columns]]
