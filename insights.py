"""Findings, action plan and SDG 12 helpers for HealthPulse AI.

Pure pandas/numpy (no Streamlit) so the maths can be tested on its own.
Everything is computed from the dataset's observed columns, except the SDG 12
outcomes, which use explicit user-set assumptions (the dataset has no inventory,
procurement or energy records).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MODEL_FEATURES = [
    "beds_per_1000", "icu_occupancy_pct", "ed_4hr_pct", "health_spend_per_capita_usd",
    "doctors_per_1000", "nurses_per_1000", "vacancy_rate_pct", "burnout_index",
    "pandemic_phase", "healthcare_model", "area_type",
]
CATEGORICAL = ["pandemic_phase", "healthcare_model", "area_type"]
FEATURE_LABELS = {
    "beds_per_1000": "bed capacity", "icu_occupancy_pct": "ICU occupancy",
    "ed_4hr_pct": "ER 4-hour performance", "health_spend_per_capita_usd": "health spend per person",
    "doctors_per_1000": "doctors per 1,000", "nurses_per_1000": "nurses per 1,000",
    "vacancy_rate_pct": "staff vacancy", "burnout_index": "staff burnout",
    "pandemic_phase": "pandemic phase", "healthcare_model": "healthcare model",
    "area_type": "area type",
}
DRIVER_ACTIONS = {
    "ICU Load": "Check ICU use and patient flow in the regions with higher scores.",
    "Bed Shortage": "Check bed capacity and how long patients stay in hospital.",
    "ER 4-Hr Delays": "Look at how patients move through emergency care.",
    "Elective Backlog": "Review how planned-care waiting lists are managed.",
    "Staff Vacancies": "Check staff vacancies, hiring and work schedules.",
    "Staff Burnout": "Look at staff burnout and what support may be available.",
}
PRIORITY_ORDER = ["Critical Priority", "High Priority", "Medium Priority"]


def _join(items) -> str:
    items = [str(i) for i in items]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def compute_findings(
    profile: pd.DataFrame,
    full_profile: pd.DataFrame,
    master: pd.DataFrame,
    feature_importance: pd.DataFrame,
    ml_metrics: dict,
    driver_cols: dict,
) -> list[dict]:
    """Return up to five data-driven findings, each with evidence and a next action."""
    findings: list[dict] = []
    n = len(profile)
    if n == 0 or master.empty:
        return findings

    # 1. Capacity strain
    crit = profile[profile["CSI"] > 50]
    if len(crit):
        worst = crit.nlargest(3, "CSI")["system_name"].tolist()
        findings.append(dict(
            tag="Capacity pressure",
            headline=(f"{len(crit)} of {n} selected regions are above this demo's review line of 50, "
                      f"representing about {crit['population_thousands'].sum() / 1000:.1f} million people"),
            evidence=f"Highest scores: {_join(worst)}.",
            action="Check bed capacity and ICU use first. These scores are prompts to investigate, not instructions.",
        ))
    else:
        findings.append(dict(
            tag="Capacity pressure",
            headline="No selected region is above this demo's review line of 50",
            evidence=f"The average score in this view is {profile['CSI'].mean():.1f} out of 100.",
            action="Try another country, region or time period to compare the pattern.",
        ))

    # 2. What separates strained regions from the rest
    if 0 < len(crit) < n:
        flag = master["system_id"].isin(crit["system_id"])
        cols = list(driver_cols.values())
        gaps = (master.loc[flag, cols].mean() - master.loc[~flag, cols].mean()).dropna()
        gaps = gaps.sort_values(ascending=False)
        label_for = {v: k for k, v in driver_cols.items()}
        if len(gaps) >= 2 and gaps.iloc[0] > 0:
            top, second = label_for[gaps.index[0]], label_for[gaps.index[1]]
            simple_labels = {
                "ICU Load": "ICU use",
                "Bed Shortage": "bed capacity",
                "ER 4-Hr Delays": "emergency delays",
                "Elective Backlog": "planned-care waits",
                "Staff Vacancies": "staff vacancies",
                "Staff Burnout": "staff burnout",
            }
            findings.append(dict(
                tag="Strain drivers",
                headline=(f"{simple_labels.get(top, top)} show the biggest score gap "
                          f"({gaps.iloc[0]:+.0f} points out of 100)"),
                evidence=f"Next biggest gap: {simple_labels.get(second, second)} ({gaps.iloc[1]:+.0f} points).",
                action=DRIVER_ACTIONS.get(top, "Review this driver first."),
            ))

    # 3. Pandemic recovery
    pre, acute, post = ("elective_wait_weeks_Pre-Pandemic", "elective_wait_weeks_Acute Pandemic",
                        "elective_wait_weeks_Post-Pandemic")
    if {pre, acute, post}.issubset(profile.columns):
        p, a, q = profile[pre].mean(), profile[acute].mean(), profile[post].mean()
        worse = int((profile["elective_wait_recovery_pct"] < 0).sum())
        if pd.notna(p) and pd.notna(a) and pd.notna(q) and p > 0:
            findings.append(dict(
                tag="Pandemic recovery",
                headline=(f"Waits averaged {a:.1f} weeks during the peak and {q:.1f} afterward, "
                          f"compared with {p:.1f} before the pandemic ({(q / p - 1) * 100:+.0f}%)."),
                evidence=(f"{worse} of {n} selected regions now have longer waits than during the peak." if worse
                          else f"All {n} selected regions have waits at or below their peak-period average."),
                action=("Compare staffing and wait patterns in the regions whose waits have not fallen."
                        if worse else "Compare regions that recovered faster to see what questions they raise."),
            ))

    # 4. Spend without outcome (link to efficient use of resources)
    if {"spend_z", "wait_z", "income_group"}.issubset(profile.columns):
        tier_spend = full_profile.groupby("income_group")["health_spend_per_capita_usd"].mean()
        tier_wait = full_profile.groupby("income_group")["elective_wait_weeks"].mean()
        mask = (profile["spend_z"] > 0) & (profile["wait_z"] > 0)
        sub = profile[mask]
        if len(sub):
            spend_prem = (sub["health_spend_per_capita_usd"] / sub["income_group"].map(tier_spend) - 1).mean() * 100
            wait_prem = (sub["elective_wait_weeks"] / sub["income_group"].map(tier_wait) - 1).mean() * 100
            findings.append(dict(
                tag="Resource efficiency",
                headline=(f"{len(sub)} regions spend more and still have longer waits than the average for their income group"),
                evidence=(f"On average they spend {spend_prem:.0f}% more per person and wait {wait_prem:.0f}% longer "
                          "than that group."),
                action="Look at how spending and waiting lists are managed before assuming more spending will shorten waits.",
            ))

    # 5. What the wait-time model leans on
    if feature_importance is not None and len(feature_importance):
        imp = feature_importance.copy()

        def group(name: str) -> str:
            for c in CATEGORICAL:
                if name.startswith(c + "_"):
                    return c
            return name

        agg = imp.assign(group=imp["Feature"].map(group)).groupby("group")["Importance"].sum()
        agg = agg.sort_values(ascending=False)
        top3 = agg.head(3)
        names = [FEATURE_LABELS.get(g, g.replace("_", " ")) for g in top3.index]
        findings.append(dict(
            tag="Model signal",
            headline=f"The model's wait estimates rely most on {_join(names)}",
            evidence=(f"On later test data, its average error was {ml_metrics['rf_mae']:.1f} weeks, compared with "
                      f"{ml_metrics['baseline_mae']:.1f} weeks for a simple baseline. The data is simulated."),
            action="Use estimates as examples only. The model has not been tested on real health systems.",
        ))
    return findings


def action_plan(profile: pd.DataFrame) -> pd.DataFrame:
    """Group regions by flag and focus area into a prioritised action table."""
    if profile.empty:
        return pd.DataFrame()
    df = profile.copy()
    df["first_action"] = df["Strategic_Actions"].str.split(";").str[0].str.strip()
    g = df.groupby(["Priority_Level", "Intervention_Category"], as_index=False).agg(
        Regions=("system_id", "count"),
        People_M=("population_thousands", lambda s: s.sum() / 1000),
        Avg_strain=("CSI", "mean"),
        First_action=("first_action", "first"),
    )
    g["_rank"] = g["Priority_Level"].map({p: i for i, p in enumerate(PRIORITY_ORDER)})
    g = g.sort_values(["_rank", "Regions"], ascending=[True, False]).drop(columns="_rank")
    return g.rename(columns={
        "Priority_Level": "Priority", "Intervention_Category": "Focus area",
        "People_M": "People (M)", "Avg_strain": "Avg strain", "First_action": "First action",
    })


def sdg12_outcomes(
    region_count: int, total_inventory: float, waste_rate: float, waste_reduction: float,
    base_buffer_days: float, scenario_buffer_days: float, stockout_rate: float,
    energy_per_region: float, energy_gain: float, carbon_factor: float,
    bed_cost: float, reinvest_share: float,
) -> dict:
    """Modelled SDG 12 outcomes from explicit assumptions (percent inputs are 0-100)."""
    waste_avoided = total_inventory * waste_rate / 100 * waste_reduction / 100
    buffer_gain = (max(0.0, 1.0 - base_buffer_days / scenario_buffer_days)
                   if scenario_buffer_days > base_buffer_days else 0.0)
    energy_saved = energy_per_region * region_count * energy_gain / 100
    return dict(
        waste_avoided=waste_avoided,
        risk_reduction_pp=stockout_rate * buffer_gain,
        working_capital=total_inventory * (scenario_buffer_days - base_buffer_days) / 365.0,
        energy_saved=energy_saved,
        emissions=energy_saved * carbon_factor,
        beds_funded=(waste_avoided * reinvest_share / bed_cost) if bed_cost > 0 else 0.0,
    )


def bed_response_curve(model, master: pd.DataFrame, system_ids, max_pct: int = 30, step: int = 2) -> pd.DataFrame:
    """Average predicted elective wait as bed capacity rises, for the given regions' latest quarter."""
    latest = master.sort_values("quarter_start_date").groupby("system_id").tail(1)
    latest = latest[latest["system_id"].isin(set(system_ids))]
    X = latest[MODEL_FEATURES].dropna()
    if X.empty:
        return pd.DataFrame(columns=["bed_increase_pct", "predicted_wait"])
    rows = []
    for pct in range(0, max_pct + 1, step):
        Xg = X.copy()
        Xg["beds_per_1000"] = Xg["beds_per_1000"] * (1 + pct / 100)
        rows.append({"bed_increase_pct": pct, "predicted_wait": float(model.predict(Xg).mean())})
    return pd.DataFrame(rows)


def wait_at(curve: pd.DataFrame, pct: float) -> float:
    """Predicted wait at a given bed increase (percent), clipped to the curve's range."""
    return float(np.interp(pct, curve["bed_increase_pct"], curve["predicted_wait"]))
