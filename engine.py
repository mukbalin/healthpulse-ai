import os
from functools import lru_cache
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

SYNTHETIC_FOOTER = (
    "Source: HealthPulse AI Synthetic Dataset (2018–2024). "
    "Simulated figures for scenario modeling only; not real-world statistics."
)

PHASE_ORDER = ["Pre-Pandemic", "Acute Pandemic", "Recovery", "Post-Pandemic"]


def resolve_data_dir(custom_dir: str | None = None) -> str:
    """Locate the directory containing the 5 HealthPulse AI CSV datasets."""
    candidates = [custom_dir, "data", ".", "/content"]
    for folder in candidates:
        if folder and os.path.exists(os.path.join(folder, "country.csv")):
            return folder
    raise FileNotFoundError(
        "Could not find country.csv. Place all 5 CSV files inside the 'data/' folder."
    )


def _min_max_normalize(series: pd.Series, invert: bool = False) -> pd.Series:
    s_min, s_max = series.min(), series.max()
    if s_max == s_min:
        return series * 0.0
    norm = (series - s_min) / (s_max - s_min) * 100.0
    return 100.0 - norm if invert else norm


def generate_recommendation(row: pd.Series) -> pd.Series:
    """Priority-preserving triage rule engine (CSI > 50 never downgraded)."""
    csi = row["CSI"]
    eff = row["Efficiency_Score"]
    rec_rate = row["elective_wait_recovery_pct"]

    actions = []
    categories = []
    priority = "Medium Priority"

    if csi > 50:
        priority = "Critical Priority"
        categories.append("Capacity Optimization")
        actions.append(
            "Immediate physical capacity expansion (expand bed count, optimize ICU workflows)."
        )
        actions.append(
            "Activate mutual aid protocols with adjacent less-strained health regions."
        )

    if rec_rate < 0:
        if priority != "Critical Priority":
            priority = "High Priority"
        categories.append("Workforce Retention")
        actions.append(
            "Implement intensive retention packages, burnout-reduction programs, and targeted recruiting."
        )
        actions.append(
            "Review local clinical vacancy rates and introduce flexible shift-scheduling models."
        )

    if eff < -1.0:
        if priority == "Medium Priority":
            priority = "High Priority"
        categories.append("Efficiency-Based Allocation")
        actions.append(
            "Conduct an operational audit of within-income-tier spending versus clinical throughput."
        )
        actions.append(
            "Standardize elective wait list management procedures to reduce backlog."
        )

    if not actions:
        categories.append("Continuous Improvement")
        actions.append(
            "Maintain current spending-to-outcome ratio; share best practices in operational efficiency."
        )

    return pd.Series(
        {
            "Priority_Level": priority,
            "Intervention_Category": " + ".join(categories),
            "Strategic_Actions": "; ".join(actions),
        }
    )


@lru_cache(maxsize=2)
def load_and_compute_all(custom_dir: str | None = None) -> dict:
    """Load datasets, compute all validated analytics, and train the protected ML model."""
    data_dir = resolve_data_dir(custom_dir)

    country_df = pd.read_csv(os.path.join(data_dir, "country.csv"))
    date_df = pd.read_csv(os.path.join(data_dir, "date.csv"))
    system_df = pd.read_csv(os.path.join(data_dir, "health_system.csv"))
    workforce_df = pd.read_csv(os.path.join(data_dir, "workforce.csv"))
    perf_df = pd.read_csv(os.path.join(data_dir, "fact_health_performance.csv"))

    # Master quarterly dataset enriched with date, country, system, and same-year Q4 workforce survey
    master_df = (
        perf_df.merge(date_df, on="date_id")
        .merge(country_df, on="country_id")
        .merge(system_df, on="system_id", suffixes=("", "_sys"))
        .merge(
            workforce_df[
                [
                    "system_id",
                    "survey_year",
                    "doctors_per_1000",
                    "nurses_per_1000",
                    "vacancy_rate_pct",
                    "burnout_index",
                ]
            ],
            left_on=["system_id", "year"],
            right_on=["system_id", "survey_year"],
        )
    )

    # 1. Capacity-Strain Indicator (CSI: 0-100 across 6 normalized metrics)
    master_df["norm_icu_occupancy"] = _min_max_normalize(master_df["icu_occupancy_pct"])
    master_df["norm_beds"] = _min_max_normalize(master_df["beds_per_1000"], invert=True)
    master_df["norm_ed_4hr"] = _min_max_normalize(master_df["ed_4hr_pct"], invert=True)
    master_df["norm_elective_wait"] = _min_max_normalize(master_df["elective_wait_weeks"])
    master_df["norm_vacancy_rate"] = _min_max_normalize(master_df["vacancy_rate_pct"])
    master_df["norm_burnout"] = _min_max_normalize(master_df["burnout_index"])

    strain_cols = [
        "norm_icu_occupancy",
        "norm_beds",
        "norm_ed_4hr",
        "norm_elective_wait",
        "norm_vacancy_rate",
        "norm_burnout",
    ]
    master_df["CSI"] = master_df[strain_cols].mean(axis=1)

    # 2. System-level aggregations & Income-Tier Stratified Efficiency Score
    system_summary = (
        master_df.groupby(
            [
                "system_id",
                "system_name",
                "country_name",
                "who_region",
                "income_group",
                "healthcare_model",
                "is_eu_member",
                "area_type",
                "population_thousands",
            ],
            as_index=False,
        )
        .agg(
            CSI=("CSI", "mean"),
            health_spend_per_capita_usd=("health_spend_per_capita_usd", "mean"),
            elective_wait_weeks=("elective_wait_weeks", "mean"),
            icu_occupancy_pct=("icu_occupancy_pct", "mean"),
            ed_4hr_pct=("ed_4hr_pct", "mean"),
            beds_per_1000=("beds_per_1000", "mean"),
            avg_length_of_stay_days=("avg_length_of_stay_days", "mean"),
            doctors_per_1000=("doctors_per_1000", "mean"),
            nurses_per_1000=("nurses_per_1000", "mean"),
            vacancy_rate_pct=("vacancy_rate_pct", "mean"),
            burnout_index=("burnout_index", "mean"),
        )
    )

    system_summary["spend_z"] = system_summary.groupby("income_group")[
        "health_spend_per_capita_usd"
    ].transform(lambda s: (s - s.mean()) / s.std(ddof=1))
    system_summary["wait_z"] = system_summary.groupby("income_group")[
        "elective_wait_weeks"
    ].transform(lambda s: (s - s.mean()) / s.std(ddof=1))
    system_summary["Efficiency_Score"] = -(
        system_summary["spend_z"] + system_summary["wait_z"]
    )

    # 3. Pandemic Resilience & Post-Peak Recovery
    phase_agg = (
        master_df.groupby(["system_name", "pandemic_phase"], as_index=False)[
            ["elective_wait_weeks", "icu_occupancy_pct", "vacancy_rate_pct", "CSI"]
        ]
        .mean()
    )
    pivoted = phase_agg.pivot(
        index="system_name", columns="pandemic_phase"
    ).reset_index()
    pivoted.columns = [
        "_".join(col).strip("_") if isinstance(col, tuple) else col
        for col in pivoted.columns
    ]
    pivoted["elective_wait_recovery_pct"] = (
        (
            pivoted["elective_wait_weeks_Acute Pandemic"]
            - pivoted["elective_wait_weeks_Post-Pandemic"]
        )
        / pivoted["elective_wait_weeks_Acute Pandemic"]
    ) * 100.0
    pivoted["vacancy_rate_recovery_pct"] = (
        (
            pivoted["vacancy_rate_pct_Acute Pandemic"]
            - pivoted["vacancy_rate_pct_Post-Pandemic"]
        )
        / pivoted["vacancy_rate_pct_Acute Pandemic"]
    ) * 100.0

    # 4. Merge into master System Profile & Apply Recommendation Engine
    system_profile = system_summary.merge(
        pivoted[
            [
                "system_name",
                "elective_wait_weeks_Pre-Pandemic",
                "elective_wait_weeks_Acute Pandemic",
                "elective_wait_weeks_Post-Pandemic",
                "elective_wait_recovery_pct",
                "vacancy_rate_recovery_pct",
            ]
        ],
        on="system_name",
    )
    recs = system_profile.apply(generate_recommendation, axis=1)
    system_profile = pd.concat([system_profile, recs], axis=1)

    # 5. Challenge Brief Cuts: UK vs EU & WHO Disease Trends
    master_df["cohort"] = np.where(
        master_df["country_name"] == "United Kingdom",
        "United Kingdom",
        np.where(master_df["is_eu_member"], "EU Members", "Other"),
    )
    uk_eu_df = master_df[master_df["cohort"].isin(["United Kingdom", "EU Members"])]
    uk_eu_yearly = (
        uk_eu_df.groupby(["cohort", "country_name", "year"], as_index=False)[
            ["health_spend_per_capita_usd", "elective_wait_weeks", "vacancy_rate_pct", "CSI"]
        ]
        .mean()
        .groupby(["cohort", "year"], as_index=False)[
            ["health_spend_per_capita_usd", "elective_wait_weeks", "vacancy_rate_pct", "CSI"]
        ]
        .mean()
    )

    who_yearly = (
        master_df.groupby(["who_region", "country_name", "year"], as_index=False)[
            [
                "respiratory_illness_pct",
                "cardiovascular_prevalence_pct",
                "diabetes_prevalence_pct",
                "cancer_incidence_per_100k",
            ]
        ]
        .mean()
        .groupby(["who_region", "year"], as_index=False)[
            [
                "respiratory_illness_pct",
                "cardiovascular_prevalence_pct",
                "diabetes_prevalence_pct",
                "cancer_incidence_per_100k",
            ]
        ]
        .mean()
    )

    # 6. Protected Leakage-Free Random Forest Pipeline (Train <= 2022, Test 2023-2024)
    m_ml = (
        perf_df.merge(date_df, on="date_id")
        .merge(country_df, on="country_id")
        .merge(system_df[["system_id", "area_type"]], on="system_id")
    )
    m_ml["lagged_workforce_year"] = m_ml["year"] - 1
    ml_df = m_ml.merge(
        workforce_df,
        left_on=["system_id", "lagged_workforce_year"],
        right_on=["system_id", "survey_year"],
        suffixes=("", "_wf"),
    )

    features = [
        "beds_per_1000",
        "icu_occupancy_pct",
        "ed_4hr_pct",
        "health_spend_per_capita_usd",
        "doctors_per_1000",
        "nurses_per_1000",
        "vacancy_rate_pct",
        "burnout_index",
        "pandemic_phase",
        "healthcare_model",
        "area_type",
    ]
    ml_clean = ml_df[features + ["elective_wait_weeks", "year"]].dropna()

    train_mask = ml_clean["year"] <= 2022
    test_mask = ml_clean["year"] >= 2023

    X_train = ml_clean.loc[train_mask, features]
    y_train = ml_clean.loc[train_mask, "elective_wait_weeks"]
    X_test = ml_clean.loc[test_mask, features]
    y_test = ml_clean.loc[test_mask, "elective_wait_weeks"]

    categorical_features = ["pandemic_phase", "healthcare_model", "area_type"]
    numeric_features = [c for c in features if c not in categorical_features]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", "passthrough", numeric_features),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
        ]
    )
    model_pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", RandomForestRegressor(n_estimators=100, random_state=42)),
        ]
    )
    model_pipeline.fit(X_train, y_train)
    y_pred = model_pipeline.predict(X_test)

    baseline_pred = np.full_like(y_test, fill_value=y_train.mean())
    ml_metrics = {
        "rf_mae": float(mean_absolute_error(y_test, y_pred)),
        "rf_r2": float(r2_score(y_test, y_pred)),
        "baseline_mae": float(mean_absolute_error(y_test, baseline_pred)),
        "baseline_r2": float(r2_score(y_test, baseline_pred)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
    }

    regressor = model_pipeline.named_steps["regressor"]
    ohe_cols = list(
        model_pipeline.named_steps["preprocessor"]
        .named_transformers_["cat"]
        .get_feature_names_out(categorical_features)
    )
    feature_importance = (
        pd.DataFrame(
            {
                "Feature": numeric_features + ohe_cols,
                "Importance": regressor.feature_importances_,
            }
        )
        .sort_values(by="Importance", ascending=False)
        .reset_index(drop=True)
    )

    return {
        "master_df": master_df,
        "system_profile": system_profile,
        "uk_eu_yearly": uk_eu_yearly,
        "who_yearly": who_yearly,
        "model_pipeline": model_pipeline,
        "ml_metrics": ml_metrics,
        "feature_importance": feature_importance,
    }


def predict_elective_wait(
    model_pipeline: Pipeline,
    beds_per_1000: float,
    icu_occupancy_pct: float,
    ed_4hr_pct: float,
    health_spend_per_capita_usd: float,
    doctors_per_1000: float,
    nurses_per_1000: float,
    vacancy_rate_pct: float,
    burnout_index: float,
    pandemic_phase: str,
    healthcare_model: str,
    area_type: str,
) -> float:
    """Predict expected elective wait weeks for a custom scenario row."""
    row = pd.DataFrame(
        [
            {
                "beds_per_1000": beds_per_1000,
                "icu_occupancy_pct": icu_occupancy_pct,
                "ed_4hr_pct": ed_4hr_pct,
                "health_spend_per_capita_usd": health_spend_per_capita_usd,
                "doctors_per_1000": doctors_per_1000,
                "nurses_per_1000": nurses_per_1000,
                "vacancy_rate_pct": vacancy_rate_pct,
                "burnout_index": burnout_index,
                "pandemic_phase": pandemic_phase,
                "healthcare_model": healthcare_model,
                "area_type": area_type,
            }
        ]
    )
    return float(model_pipeline.predict(row)[0])
