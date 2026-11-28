from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import engine
import insights
import landing


PAGE_TITLE = "HealthPulse AI"
SUBTITLE = "Simulated health-system capacity, recovery and SDG 12 supply-and-waste explorer"
SCOPE_NOTICE = (
    "Hackathon Analysis & Demonstration Tool: Explore where simulated health regions show "
    "capacity strain, compare pandemic and recovery patterns, inspect workforce and disease "
    "trends, and test hypothetical elective-wait or supply-chain scenarios. Meant to "
    "communicate findings and prompt further investigation—not to direct real clinical or "
    "procurement decisions, as the competition performance data is synthetic and "
    "supply/energy scenarios use assumed inputs."
)
FOOTER_NOTE = (
    "Built for hackathon analysis and demonstration to prompt further investigation—not to "
    "direct real clinical or procurement decisions."
)
FILTERS = [
    ("WHO Region", "who_region", "filter_who_region"),
    ("Income Group", "income_group", "filter_income"),
    ("Country", "country_name", "filter_country"),
    ("Healthcare Model", "healthcare_model", "filter_model"),
    ("Region", "system_name", "filter_system"),
]
PRIMARY_FILTERS = {"who_region", "income_group", "country_name"}
TREND_METRICS = {
    "Elective wait (weeks)": "elective_wait_weeks",
    "Health spend per person (USD)": "health_spend_per_capita_usd",
    "Staff vacancy rate (%)": "vacancy_rate_pct",
    "Capacity strain score": "CSI",
}
DISEASE_METRICS = {
    "Respiratory Illness": "respiratory_illness_pct",
    "Cardiovascular": "cardiovascular_prevalence_pct",
    "Diabetes": "diabetes_prevalence_pct",
    "Cancer Incidence": "cancer_incidence_per_100k",
}
STRAIN_DRIVERS = {
    "ICU Load": "norm_icu_occupancy",
    "Bed Shortage": "norm_beds",
    "ER 4-Hr Delays": "norm_ed_4hr",
    "Elective Backlog": "norm_elective_wait",
    "Staff Vacancies": "norm_vacancy_rate",
    "Staff Burnout": "norm_burnout",
}
MODEL_NUMERIC_INPUTS = [
    ("beds_per_1000", "Beds per 1,000"),
    ("icu_occupancy_pct", "ICU occupancy (%)"),
    ("ed_4hr_pct", "ER within 4 hours (%)"),
    ("health_spend_per_capita_usd", "Spend per capita (USD)"),
    ("doctors_per_1000", "Doctors per 1,000"),
    ("nurses_per_1000", "Nurses per 1,000"),
    ("vacancy_rate_pct", "Staff vacancy (%)"),
    ("burnout_index", "Burnout index"),
]
MODEL_CATEGORICAL_INPUTS = [
    ("pandemic_phase", "Pandemic phase"),
    ("healthcare_model", "Healthcare model"),
    ("area_type", "Area type"),
]
PHASE_COLORS = {
    "Pre-Pandemic": "#6B7C93",
    "Acute Pandemic": "#D92D4C",
    "Recovery": "#E2A400",
    "Post-Pandemic": "#22A06B",
}
PRIORITY_COLORS = {
    "Critical Priority": "#D92D4C",
    "High Priority": "#F2711C",
    "Medium Priority": "#E2A400",
}

TEAL, NAVY, MUTED, GRID = "#0F9D8A", "#12263F", "#6B7C93", "#E9EEF4"
CATEGORY_COLORS = {
    "Low": "#22A06B",
    "Elevated": "#E2A400",
    "High": "#F2711C",
    "Critical": "#D92D4C",
}
PALETTE = [TEAL, NAVY, "#22A06B", "#E2A400", "#F2711C", "#D92D4C", "#6B7C93"]
STRAIN_SCALE = [
    [0.0, "#22A06B"],
    [0.35, "#E2A400"],
    [0.65, "#F2711C"],
    [1.0, "#D92D4C"],
]

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input {{
  font-family: 'Inter', sans-serif !important;
}}
.block-container {{ padding-top: 1.15rem; padding-bottom: 1.5rem; max-width: 1500px; }}
#MainMenu, footer {{ visibility: hidden; }}
.stApp{{background:#F5F8FB}}
[data-testid="stHeader"]{{background:transparent}}
.block-container h3{{font-size:1.3rem;font-weight:800;letter-spacing:-.015em;color:#12263F;margin:.2rem 0 .1rem}}
.block-container h4{{font-size:1.02rem;font-weight:700;color:#12263F;margin:.1rem 0 0}}
[data-testid="stCaptionContainer"]{{color:#6B7C93}}
[data-testid="stPlotlyChart"]{{background:#fff;border:1px solid #E9EEF4;border-radius:16px;padding:10px 12px 4px;box-shadow:0 1px 3px rgba(18,38,63,.05)}}
[data-testid="stMetric"]{{background:#fff;border:1px solid #E9EEF4;border-radius:14px;padding:12px 14px;box-shadow:0 1px 2px rgba(18,38,63,.04)}}
[data-testid="stMetricLabel"]{{color:#6B7C93}}
[data-testid="stMetricValue"]{{color:#12263F;font-weight:800;letter-spacing:-.02em;font-size:1.4rem}}
[data-testid="stMetricValue"] > div{{white-space:normal;overflow:visible;text-overflow:clip;line-height:1.2}}
[data-testid="stDataFrame"]{{border:1px solid #E9EEF4;border-radius:14px;overflow:hidden}}
[data-testid="stExpander"]{{background:#fff;border:1px solid #E9EEF4 !important;border-radius:14px}}
[data-testid="stVerticalBlockBorderWrapper"]{{border-radius:16px}}
[data-baseweb="tab-list"]{{gap:4px;border-bottom:1px solid #E1E8F0}}
button[data-baseweb="tab"]{{height:46px;padding:0 16px;color:#6B7C93;font-weight:600;background:transparent}}
button[data-baseweb="tab"][aria-selected="true"]{{color:#0F6F7C;font-weight:700}}
[data-baseweb="tab-highlight"]{{background:#0F9D8A !important;height:3px;border-radius:3px}}
[data-baseweb="tag"]{{background:#DDF3EF !important;color:#0B675D !important;border-radius:6px}}
[data-baseweb="tag"] span{{color:#0B675D !important}}
.kpi{{transition:transform .15s ease,box-shadow .15s ease}}
.kpi:hover{{transform:translateY(-2px);box-shadow:0 8px 20px rgba(18,38,63,.08)}}
[data-testid="stSidebar"]{{background:#FFFFFF;border-right:1px solid #E9EEF4;box-shadow:none}}
[data-testid="stSidebar"] > div:first-child{{background:transparent}}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{{gap:.6rem}}
[data-testid="stSidebar"] label{{color:#12263F !important;font-size:.78rem !important;font-weight:650 !important}}
[data-testid="stSidebar"] [data-testid="stButton"] button{{border:1px solid #D7E5F0;border-radius:10px;background:#F5F8FB;color:#12263F;font-weight:650}}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{{border-color:#0F9D8A;color:#0B675D;background:#EAF7F5}}
.explorer-header{{padding:14px 16px;margin:0 0 4px;border-radius:14px;background:linear-gradient(120deg,#0B3B4A 0%,#0F6F7C 60%,#0F9D8A 100%)}}
.explorer-header .eyeline{{display:block;color:#A7F0E4;font-size:.64rem;font-weight:800;letter-spacing:.13em;text-transform:uppercase;margin-bottom:6px}}
.explorer-header strong{{display:block;color:#fff;font-size:1.1rem;letter-spacing:-.02em}}
.explorer-header small{{display:block;color:#D5ECE9;font-size:.76rem;line-height:1.4;margin-top:4px}}
.side-section{{display:flex;align-items:center;gap:8px;margin:14px 0 6px;color:#0F6F7C;font-size:.66rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase}}
.side-section:before{{content:"";display:block;width:15px;height:2px;background:#0F9D8A;border-radius:2px}}
.explorer-count{{padding:10px 12px;margin:6px 0 4px;border:1px solid #BFE6DF;border-radius:12px;background:#EAF7F5;color:#0B675D;font-size:.8rem;font-weight:700;line-height:1.35}}
.explorer-count span{{display:block;color:#6B7C93;font-size:.7rem;font-weight:500;margin-top:2px}}
.explorer-reset-label{{color:#6B7C93;font-size:.72rem}}
.explorer-note{{padding:10px 12px;border:1px solid #F3DFA2;border-radius:12px;background:#FFF8E6;color:#6B5300;font-size:.74rem;line-height:1.45}}
.hero {{
  background: linear-gradient(120deg, #0B3B4A 0%, #0F6F7C 55%, {TEAL} 100%);
  border-radius: 18px; padding: 24px 28px; color: #fff; display: flex;
  justify-content: space-between; align-items: center; gap: 20px; margin-bottom: 16px;
}}
.hero h1 {{ margin: 6px 0 4px; font-size: 2rem; font-weight: 800; letter-spacing: -.025em; color: #fff; }}
.hero p {{ margin: 0; opacity: .9; max-width: 720px; font-size: .96rem; line-height: 1.45; }}
.eyebrow {{
  display: inline-block; font-size: .72rem; font-weight: 700; letter-spacing: .06em;
  background: rgba(255,255,255,.16); padding: 4px 10px; border-radius: 999px;
}}
.hero-meta {{ text-align: right; font-size: .82rem; opacity: .9; white-space: nowrap; }}
.hero-meta b {{ font-size: 1rem; }}
.kpi-grid {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: .65rem; margin: .8rem 0 1rem; }}
.kpi {{
  background: #fff; border: 1px solid {GRID}; border-radius: 14px; padding: 13px 15px 9px;
  box-shadow: 0 1px 2px rgba(18,38,63,.04); min-width: 0;
}}
.kpi .lab {{ font-size: .72rem; font-weight: 700; color: {MUTED}; text-transform: uppercase; letter-spacing: .05em; }}
.kpi .val {{ font-size: 1.55rem; font-weight: 800; color: {NAVY}; letter-spacing: -.02em; line-height: 1.15; margin: 5px 0 3px; }}
.kpi .dlt {{ font-size: .76rem; font-weight: 600; }}
.kpi .dlt.good {{ color: #1B8A5A; }} .kpi .dlt.bad {{ color: #D92D4C; }} .kpi .dlt.flat {{ color: {MUTED}; }}
.kpi svg {{ display: block; margin-top: 5px; }}
.card {{ background: #fff; border: 1px solid {GRID}; border-radius: 14px; padding: 15px 17px; margin-bottom: 12px; }}
.card h4 {{ margin: 0 0 4px; font-size: .95rem; color: {NAVY}; }}
.insight {{
  background: #fff; border: 1px solid {GRID}; border-left: 4px solid {TEAL};
  border-radius: 11px; padding: 11px 14px; margin-bottom: 10px; font-size: .88rem;
  line-height: 1.4; color: {NAVY};
}}
.section-title {{ font-size: 1.05rem; font-weight: 700; color: {NAVY}; margin: 6px 0 2px; }}
.section-sub {{ color: {MUTED}; font-size: .84rem; margin-bottom: 8px; }}
.result-big {{ font-size: 2rem; font-weight: 800; letter-spacing: -.02em; color: {NAVY}; }}
.note {{ background: #FFF8E6; border: 1px solid #F3DFA2; color: #6B5300; border-radius: 11px; padding: 10px 14px; font-size: .82rem; }}
.region-count-badge {{ margin-top:.75rem; padding:.45rem .6rem; border:1px solid #D7E5F0; border-radius:7px; background:#F0F7FA; color:{NAVY}; font-size:.78rem; font-weight:600; }}
.scope-note {{ background:#FFF; border:1px solid {GRID}; border-radius:10px; padding:10px 13px; color:{MUTED}; font-size:.84rem; }}
@media (max-width: 1000px) {{
  .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .hero {{ align-items:flex-start; flex-direction:column; }}
  .hero-meta {{ text-align:left; }}
}}
@media (max-width: 640px) {{ .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} .hero {{ align-items:flex-start; flex-direction:column; }} .hero-meta {{ text-align:left; }} }}
@media (min-width: 1100px) {{
  [data-testid="stSidebar"] {{ width: 20.5rem !important; min-width: 20.5rem !important; }}
  [data-testid="stSidebar"] > div:first-child {{ padding: 1rem .9rem 1.2rem; }}
}}
@media (min-width: 641px) and (max-width: 1099px) {{
  [data-testid="stSidebar"] {{ width: 17rem !important; min-width: 17rem !important; }}
  [data-testid="stSidebar"] > div:first-child {{ padding: .8rem .75rem 1rem; }}
}}
@media (max-width: 640px) {{
  [data-testid="stSidebar"] {{ width: min(88vw, 22rem) !important; min-width: min(88vw, 22rem) !important; }}
  [data-testid="stSidebar"] > div:first-child {{ padding: .65rem .65rem 1rem; }}
}}
</style>
"""

PLOT_CFG = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}

EXTRA_CSS = """
<style>
.finding{background:#fff;border:1px solid #E9EEF4;border-left:4px solid #0F9D8A;border-radius:14px;padding:14px 16px;margin-bottom:12px;min-height:250px}
.finding .f-tag{display:inline-block;font-size:.66rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#0B675D;background:#DDF3EF;padding:2px 9px;border-radius:999px;margin-bottom:6px}
.finding .f-head{font-size:.98rem;font-weight:700;color:#12263F;line-height:1.35;margin-bottom:4px}
.finding .f-evid{font-size:.84rem;color:#6B7C93;line-height:1.4;margin-bottom:6px}
.finding .f-act{font-size:.84rem;color:#12263F;line-height:1.4;background:#F5F8FB;border-radius:8px;padding:7px 10px}
</style>
"""


@st.cache_resource
def get_dashboard_data() -> dict:
    return engine.load_and_compute_all()


def _apply_filters(frame: pd.DataFrame, selections: dict) -> pd.DataFrame:
    filtered = frame
    for _, column, _ in FILTERS:
        selected = selections[column]
        if selected:
            filtered = filtered[filtered[column].isin(selected)]
    return filtered


def _reset_filters(options: dict) -> None:
    for _, column, key in FILTERS:
        st.session_state[key] = []
    st.session_state["time_preset"] = "All data"


def _sidebar_filters(master: pd.DataFrame) -> dict:
    st.sidebar.markdown(
        '<div class="explorer-header"><span class="eyeline">HealthPulse AI · Data explorer</span>'
        '<strong>Explore the data</strong><small>Refine the simulated systems and observation window.</small></div>',
        unsafe_allow_html=True,
    )
    st.sidebar.markdown('<div class="side-section">01 · Filter systems</div>', unsafe_allow_html=True)
    options = {
        column: sorted(master[column].dropna().unique().tolist())
        for _, column, _ in FILTERS
    }
    selections = {}
    more = None
    for label, column, key in FILTERS:
        if key not in st.session_state:
            st.session_state[key] = []
        else:
            current = [value for value in st.session_state[key] if value in options[column]]
            if len(current) == len(options[column]):
                current = []
            if current != st.session_state[key]:
                st.session_state[key] = current
        if column in PRIMARY_FILTERS:
            target = st.sidebar
        else:
            if more is None:
                more = st.sidebar.expander("More filters")
            target = more
        selections[column] = target.multiselect(
            label,
            options[column],
            key=key,
            placeholder="All",
            help="Leave empty to include every available option.",
        )
    st.sidebar.markdown('<div class="side-section">02 · Observation window</div>', unsafe_allow_html=True)
    dates = sorted(pd.to_datetime(master["quarter_start_date"].dropna().unique()))
    if not dates:
        start, end = None, None
    else:
        earliest, latest = pd.Timestamp(dates[0]), pd.Timestamp(dates[-1])
        presets = {
            "All data": (earliest, latest),
            "Pre-pandemic (2018–2019)": (earliest, min(latest, pd.Timestamp("2019-10-01"))),
            "Pandemic (2020–2021)": (max(earliest, pd.Timestamp("2020-01-01")), min(latest, pd.Timestamp("2021-10-01"))),
            "Recovery (2022–2024)": (max(earliest, pd.Timestamp("2022-01-01")), latest),
            "Last 12 months": (max(earliest, latest - pd.DateOffset(months=9)), latest),
            "Custom range": None,
        }
        preset = st.sidebar.selectbox("Choose a period", list(presets), key="time_preset")
        if preset == "Custom range":
            selected = st.sidebar.select_slider(
                "Quarter range",
                options=dates,
                value=(earliest, latest),
                format_func=lambda value: (
                    f"{pd.Timestamp(value).year} Q{pd.Timestamp(value).quarter}"
                ),
                key="custom_quarter_range",
            )
            start, end = pd.Timestamp(selected[0]), pd.Timestamp(selected[1])
        else:
            start, end = presets[preset]
    st.sidebar.button(
        "Reset filters",
        on_click=_reset_filters,
        args=(options,),
        width="stretch",
    )
    return {"selections": selections, "start": start, "end": end}


def style(fig: go.Figure, h: int = 380, legend: bool = True, unified: bool = True) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        colorway=PALETTE,
        height=h,
        margin=dict(l=8, r=28, t=48, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=12, color=NAVY),
        hovermode="x unified" if unified else "closest",
        legend=dict(orientation="h", y=1.12, x=0, title_text=""),
        showlegend=legend,
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor=GRID,
            font=dict(color=NAVY, size=12),
        ),
    )
    fig.update_xaxes(showgrid=True, gridcolor=GRID, zerolinecolor=GRID)
    fig.update_yaxes(showgrid=True, gridcolor=GRID, zerolinecolor=GRID)
    return fig


def show(fig: go.Figure, key: str, h: int = 380, legend: bool = True, unified: bool = True) -> None:
    st.plotly_chart(
        style(fig, h=h, legend=legend, unified=unified),
        width="stretch",
        config=PLOT_CFG,
        key=key,
    )


def _chart_heading(title: str, takeaway: str) -> None:
    st.markdown(f"#### {title}")
    st.caption(takeaway)


def _get_profile_row(profile: pd.DataFrame, system_name: str) -> pd.Series:
    return profile.loc[profile["system_name"] == system_name].iloc[0]


def _get_latest_record(master: pd.DataFrame, system_name: str) -> pd.Series:
    records = master.loc[master["system_name"] == system_name].sort_values(
        "quarter_start_date"
    )
    return records.iloc[-1]


def _input_ranges(master: pd.DataFrame) -> dict:
    result = {}
    for feature, _ in MODEL_NUMERIC_INPUTS:
        values = pd.to_numeric(master[feature], errors="coerce").dropna()
        low, high = float(values.min()), float(values.max())
        if low == high:
            low, high = low - 0.1, high + 0.1
        result[feature] = (low, high)
    return result


def _safe_value(value: float, lower: float, upper: float) -> float:
    return min(max(float(value), lower), upper)


def _format_delta(value: float, units: str = "points") -> str:
    if value > 0:
        return f"{value:.1f} {units} above 50.0 critical threshold"
    if value < 0:
        return f"{abs(value):.1f} {units} below 50.0 critical threshold"
    return "At the 50.0 critical threshold"


def _sparkline(values: pd.Series, color: str) -> str:
    numeric = pd.to_numeric(values, errors="coerce").dropna().to_numpy(dtype=float)
    if len(numeric) < 2 or np.ptp(numeric) == 0:
        return ""
    x_values = np.linspace(2, 118, len(numeric))
    y_values = 26 - (numeric - numeric.min()) / np.ptp(numeric) * 22
    points = " ".join(
        f"{x:.1f},{y:.1f}" for x, y in zip(x_values, y_values)
    )
    return (
        '<svg viewBox="0 0 120 30" width="100%" height="30" '
        'preserveAspectRatio="none"><polyline fill="none" '
        f'stroke="{color}" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round" points="{points}"/></svg>'
    )


def _render_kpis(master: pd.DataFrame, end: pd.Timestamp | None) -> None:
    if master.empty or end is None:
        st.info("No observations match the selected filters and time window.")
        return
    dated_master = master.assign(
        quarter_start_date=pd.to_datetime(master["quarter_start_date"])
    )
    history = dated_master.loc[
        dated_master["quarter_start_date"] <= end
    ].groupby("quarter_start_date", as_index=False, observed=True).agg(
        CSI=("CSI", "mean"),
        elective_wait_weeks=("elective_wait_weeks", "mean"),
        icu_occupancy_pct=("icu_occupancy_pct", "mean"),
        vacancy_rate_pct=("vacancy_rate_pct", "mean"),
    ).sort_values("quarter_start_date")
    system_history = (
        dated_master.loc[dated_master["quarter_start_date"] <= end]
        .groupby(["quarter_start_date", "system_id"], as_index=False, observed=True)["CSI"]
        .mean()
    )
    system_history["high_strain"] = (system_history["CSI"] > 50).astype(int)
    system_history = (
        system_history.groupby("quarter_start_date", as_index=False, observed=True)["high_strain"]
        .sum()
        .sort_values("quarter_start_date")
    )
    if history.empty:
        st.info("No observations are available for the selected filters.")
        return

    latest = history.iloc[-1]
    target_previous = pd.Timestamp(latest["quarter_start_date"]) - pd.DateOffset(months=12)
    previous_rows = history.loc[history["quarter_start_date"] <= target_previous]
    previous = previous_rows.iloc[-1] if not previous_rows.empty else None
    strain_now = float(latest["CSI"])
    metrics = [
        ("System Strain Score", "CSI", "CSI", "points", True),
        ("Avg. Elective Wait", "elective_wait_weeks", "elective_wait_weeks", "weeks", True),
        ("ICU Occupancy", "icu_occupancy_pct", "icu_occupancy_pct", "%", True),
        ("Staff Vacancy", "vacancy_rate_pct", "vacancy_rate_pct", "%", True),
    ]
    html = '<div class="kpi-grid">'
    for label, metric_key, column, units, lower_is_better in metrics:
        current_value = float(latest[column])
        prior_value = float(previous[column]) if previous is not None else np.nan
        delta = current_value - prior_value
        improvement = (delta < 0) if lower_is_better else (delta > 0)
        direction = "▲" if delta > 0 else "▼" if delta < 0 else "■"
        state = "flat" if pd.isna(delta) or abs(delta) < 0.05 else ("good" if improvement else "bad")
        delta_text = (
            "No 12-month comparison" if pd.isna(delta)
            else f"{direction} {abs(delta):.1f} {units} vs. 12 mo ago"
        )
        color = {"good": "#1B8A5A", "bad": "#D92D4C", "flat": MUTED}[state]
        value_text = f"{current_value:.1f}{' / 100' if metric_key == 'CSI' else f' {units}'}"
        html += (
            '<div class="kpi">'
            f'<div class="lab">{label}</div><div class="val">{value_text}</div>'
            f'<div class="dlt {state}">{delta_text}</div>'
            f'{_sparkline(history[column].tail(12), color)}</div>'
        )
    current_systems = system_history.loc[
        system_history["quarter_start_date"] == latest["quarter_start_date"], "high_strain"
    ]
    previous_systems = (
        system_history.loc[
            system_history["quarter_start_date"] <= target_previous, "high_strain"
        ]
    )
    high_now = int(current_systems.iloc[-1]) if not current_systems.empty else 0
    high_before = int(previous_systems.iloc[-1]) if not previous_systems.empty else None
    count_delta = high_now - high_before if high_before is not None else None
    count_state = (
        "flat" if count_delta is None or count_delta == 0
        else "good" if count_delta < 0 else "bad"
    )
    count_arrow = "▲" if count_delta and count_delta > 0 else "▼" if count_delta and count_delta < 0 else "■"
    count_detail = (
        "No 12-month comparison" if count_delta is None
        else f"{count_arrow} {abs(count_delta)} regions vs. 12 mo ago"
    )
    count_series = system_history["high_strain"].tail(12)
    html += (
        '<div class="kpi"><div class="lab">High-Strain Regions</div>'
        f'<div class="val">{high_now}</div><div class="dlt {count_state}">{count_detail}</div>'
        f'{_sparkline(count_series, {"good": "#1B8A5A", "bad": "#D92D4C", "flat": MUTED}[count_state])}</div>'
    )
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def _overview_tab(profile: pd.DataFrame, master: pd.DataFrame) -> None:
    st.markdown("### Where to look first")
    st.caption(
        "Rank regions by one operational measure, then use the scatter plot to explore "
        "spending and waiting-time patterns."
    )
    left, right = st.columns([1.5, 1])
    with left:
        ranking = st.radio(
            "Rank regions by",
            [
                "Highest Strain Score",
                "Longest Elective Wait (Weeks)",
                "Best Within-Tier Value (Efficiency Score)",
            ],
            horizontal=True,
            label_visibility="collapsed",
        )
        top_n = st.slider("Regions shown", min_value=5, max_value=25, value=10, step=1)
    if profile.empty or master.empty:
        st.info("No regions match the selected filters.")
        return

    chart_profile = profile[
        [
            "system_id",
            "system_name",
            "country_name",
            "who_region",
            "income_group",
            "Efficiency_Score",
        ]
    ].merge(
        master.groupby("system_id", as_index=False, observed=True).agg(
            CSI=("CSI", "mean"),
            elective_wait_weeks=("elective_wait_weeks", "mean"),
            health_spend_per_capita_usd=("health_spend_per_capita_usd", "mean"),
            beds_per_1000=("beds_per_1000", "mean"),
            doctors_per_1000=("doctors_per_1000", "mean"),
            nurses_per_1000=("nurses_per_1000", "mean"),
        ),
        on="system_id",
        how="inner",
    )
    rank_column = {
        "Highest Strain Score": "CSI",
        "Longest Elective Wait (Weeks)": "elective_wait_weeks",
        "Best Within-Tier Value (Efficiency Score)": "Efficiency_Score",
    }[ranking]
    top = chart_profile.nlargest(top_n, rank_column).sort_values(rank_column)
    bar_colors = (
        [
            CATEGORY_COLORS[
                "Critical" if value >= 70 else "High" if value > 50
                else "Elevated" if value > 30 else "Low"
            ]
            for value in top["CSI"]
        ]
        if rank_column == "CSI"
        else [TEAL] * len(top)
    )
    with left:
        _chart_heading(
            ranking,
            f"Showing the top {len(top)} of {len(chart_profile)} regions in the selected time window.",
        )
        fig = px.bar(
            top,
            x=rank_column,
            y="system_name",
            orientation="h",
            hover_data=["country_name", "who_region", "CSI", "elective_wait_weeks"],
            labels={
                rank_column: ranking,
                "system_name": "Region",
                "country_name": "Country",
                "who_region": "WHO region",
            },
        )
        fig.update_traces(marker_color=bar_colors)
        fig.update_layout(yaxis=dict(title="", categoryorder="total ascending"))
        show(fig, "overview_rank", h=max(340, top_n * 28), legend=False)
    with right:
        _chart_heading(
            "Spend and elective waits",
            "Hover on a region to see workforce and bed capacity measures.",
        )
        fig = px.scatter(
            chart_profile,
            x="health_spend_per_capita_usd",
            y="elective_wait_weeks",
            color="income_group",
            color_discrete_sequence=PALETTE,
            hover_name="system_name",
            hover_data={
                "country_name": True,
                "doctors_per_1000": ":.2f",
                "nurses_per_1000": ":.2f",
                "beds_per_1000": ":.2f",
                "CSI": ":.1f",
                "health_spend_per_capita_usd": ":,.0f",
                "elective_wait_weeks": ":.1f",
            },
            labels={
                "health_spend_per_capita_usd": "Spend per capita (USD)",
                "elective_wait_weeks": "Elective wait (weeks)",
                "income_group": "Income group",
                "country_name": "Country",
            },
        )
        fig.update_traces(marker=dict(size=9, opacity=0.8))
        show(fig, "overview_spend_wait", h=480)

    if not master.empty:
        with st.expander("Quarterly strain heatmap: every region, every quarter"):
            _chart_heading(
                "Quarterly strain heatmap",
                "Each cell shows the system's mean strain score in that quarter; hover for the exact value.",
            )
            heat = master.groupby(
                ["system_name", "quarter_start_date"], as_index=False, observed=True
            )["CSI"].mean()
            order = (
                heat.groupby("system_name")["CSI"]
                .mean()
                .sort_values()
                .index.tolist()
            )
            pivot = heat.pivot(index="system_name", columns="quarter_start_date", values="CSI").reindex(order)
            fig = px.imshow(
                pivot,
                aspect="auto",
                color_continuous_scale=STRAIN_SCALE,
                zmin=0,
                zmax=100,
                labels={"x": "Quarter", "y": "Simulated region", "color": "CSI"},
            )
            fig.update_yaxes(showticklabels=len(order) <= 55, title="")
            show(fig, "overview_strain_heatmap", h=min(860, max(400, 180 + len(order) * 3)), legend=False)


def _region_inspector_tab(
    data: dict,
    profile: pd.DataFrame,
    master: pd.DataFrame,
) -> None:
    st.markdown("### Inspect one simulated region")
    if profile.empty:
        st.info("No regions match the selected filters.")
        return
    names = sorted(profile["system_name"].dropna().unique().tolist())
    default_region = "United Kingdom Region 05"
    default_index = names.index(default_region) if default_region in names else 0
    inspector_key = "inspector_region"
    if st.session_state.get(inspector_key) not in names:
        st.session_state[inspector_key] = names[default_index]
    selected_name = st.selectbox(
        "Search and select a region",
        names,
        key=inspector_key,
    )
    row = _get_profile_row(profile, selected_name)

    flag = row["Priority_Level"]
    rank_rows = profile.loc[profile["income_group"] == row["income_group"]]
    efficiency_rank = int(
        rank_rows["Efficiency_Score"].rank(ascending=False, method="min").loc[row.name]
    )
    region_records = master.loc[master["system_name"] == selected_name]
    if region_records.empty:
        st.info("No observations for this region in the selected time window.")
        return
    period = region_records[
        [
            "CSI",
            "elective_wait_weeks",
            "icu_occupancy_pct",
            "vacancy_rate_pct",
            "burnout_index",
        ]
    ].mean()
    score_items = [
        ("Investigation Flag", flag),
        ("Strain Score", f"{period['CSI']:.1f} / 100"),
        ("Elective Wait", f"{period['elective_wait_weeks']:.1f} weeks"),
        ("ICU Occupancy", f"{period['icu_occupancy_pct']:.1f}%"),
        ("Staff Vacancy", f"{period['vacancy_rate_pct']:.1f}%"),
        ("Burnout Index", f"{period['burnout_index']:.1f}"),
        ("Within-Tier Efficiency Rank", f"{efficiency_rank} of {len(rank_rows)}"),
    ]
    cards = st.columns(4)
    for index, (label, value) in enumerate(score_items):
        cards[index % 4].metric(label, value)
    st.caption(
        f"{row['country_name']} · {row['who_region']} · {row['income_group']} · "
        f"{row['healthcare_model']} · {row['area_type']} · period metrics reflect the "
        "selected time window; priority and efficiency are engine profile measures."
    )

    comparison = master[list(STRAIN_DRIVERS.values())].mean()
    driver_rows = []
    for label, column in STRAIN_DRIVERS.items():
        driver_rows.append({"Driver": label, "Comparison": "Selected region", "Score": region_records[column].mean()})
        driver_rows.append({"Driver": label, "Comparison": "Filtered average", "Score": comparison[column]})
    drivers = pd.DataFrame(driver_rows)
    _chart_heading(
        "Six strain components",
        "Engine-normalized values run from 0 to 100; higher values indicate a larger relative strain contribution.",
    )
    fig = px.bar(
        drivers,
        x="Driver",
        y="Score",
        color="Comparison",
        barmode="group",
        color_discrete_map={"Selected region": TEAL, "Filtered average": MUTED},
        labels={"Score": "Normalized component score", "Driver": ""},
        category_orders={"Driver": list(STRAIN_DRIVERS)},
    )
    show(fig, "region_driver_breakdown", h=350)

    timeline_options = {
        "Strain Score": "CSI",
        "Elective Wait (weeks)": "elective_wait_weeks",
        "ICU Occupancy (%)": "icu_occupancy_pct",
        "ER Within 4 Hours (%)": "ed_4hr_pct",
    }
    timeline_label = st.selectbox(
        "Timeline measure",
        list(timeline_options),
        key="inspector_timeline_metric",
    )
    timeline_metric = timeline_options[timeline_label]
    timeline_label = {
        "CSI": "Strain score",
        "elective_wait_weeks": "Elective wait (weeks)",
        "icu_occupancy_pct": "ICU occupancy (%)",
        "ed_4hr_pct": "ER within 4 hours (%)",
    }[timeline_metric]
    _chart_heading(
        f"Quarterly timeline · {timeline_label}",
        "Quarterly observations from 2018 to 2024; background bands mark the supplied pandemic phases.",
    )
    series = region_records.sort_values("quarter_start_date")
    fig = px.line(
        series,
        x="quarter_start_date",
        y=timeline_metric,
        markers=True,
        color="pandemic_phase",
        color_discrete_map=PHASE_COLORS,
        category_orders={"pandemic_phase": engine.PHASE_ORDER},
        labels={
            "quarter_start_date": "Quarter",
            timeline_metric: timeline_label,
            "pandemic_phase": "Pandemic phase",
        },
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E2E8F0")
    show(fig, "region_quarterly_timeline", h=380)


def _pandemic_recovery_tab(
    data: dict,
    filtered_master: pd.DataFrame,
    master: pd.DataFrame,
    filtered_profile: pd.DataFrame,
) -> None:
    st.markdown("### Pandemic recovery patterns")
    st.caption(
        "Compare annual country trends with the simulated pandemic phases. "
        "Values summarize competition data and do not describe real-world services."
    )
    st.markdown("#### Head-to-head country comparator")
    countries = sorted(filtered_profile["country_name"].dropna().unique().tolist())
    defaults = ["United Kingdom", "Germany", "France", "New Zealand"]
    defaults = [country for country in defaults if country in countries]
    if len(defaults) < 2:
        defaults = countries[: min(4, len(countries))]
    comparison_key = "country_comparison"
    if comparison_key not in st.session_state:
        st.session_state[comparison_key] = defaults
    else:
        selected = [
            country
            for country in st.session_state[comparison_key]
            if country in countries
        ][:4]
        st.session_state[comparison_key] = selected
    selected_countries = st.multiselect(
        "Countries to compare (choose 2–4)",
        countries,
        max_selections=4,
        key=comparison_key,
    )
    add_benchmark = st.toggle(
        "Add equal-weighted UK vs. EU Members benchmark",
        value=True,
        key="uk_eu_benchmark",
    )
    if len(selected_countries) < 2:
        st.info("Select at least two countries to compare.")
    else:
        compare_data = filtered_master.loc[
            filtered_master["country_name"].isin(selected_countries)
        ]
        annual = compare_data.groupby(
            ["country_name", "year"], as_index=False, observed=True
        )[list(TREND_METRICS.values())].mean()
        benchmark = pd.DataFrame()
        if add_benchmark:
            if len(filtered_master) == len(master):
                benchmark = data["uk_eu_yearly"].copy()
            else:
                benchmark_source = filtered_master.loc[
                    (filtered_master["country_name"] == "United Kingdom")
                    | filtered_master["is_eu_member"].astype(bool)
                ]
                has_uk = benchmark_source["country_name"].eq("United Kingdom").any()
                has_eu = benchmark_source["is_eu_member"].astype(bool).any()
                if has_uk and has_eu:
                    country_year = benchmark_source.groupby(
                        ["country_name", "year"], as_index=False, observed=True
                    )[list(TREND_METRICS.values())].mean()
                    country_meta = benchmark_source.groupby("country_name")["is_eu_member"].max()
                    country_year["cohort"] = np.where(
                        country_year["country_name"] == "United Kingdom",
                        "United Kingdom",
                        np.where(country_year["country_name"].map(country_meta), "EU Members", "Other"),
                    )
                    benchmark = country_year.loc[
                        country_year["cohort"].isin(["United Kingdom", "EU Members"])
                    ].groupby(["cohort", "year"], as_index=False, observed=True)[
                        list(TREND_METRICS.values())
                    ].mean()

        for label, metric in TREND_METRICS.items():
            _chart_heading(
                label,
                "Country lines average the simulated regions within each country; benchmark lines give member countries equal weight.",
            )
            fig = px.line(
                annual,
                x="year",
                y=metric,
                color="country_name",
                color_discrete_sequence=PALETTE,
                markers=True,
                labels={"year": "Year", metric: label, "country_name": "Country"},
            )
            if not benchmark.empty:
                benchmark_fig = px.line(
                    benchmark,
                    x="year",
                    y=metric,
                    color="cohort",
                    markers=True,
                    line_dash="cohort",
                    color_discrete_map={"United Kingdom": "#0F172A", "EU Members": "#64748B"},
                )
                for trace in benchmark_fig.data:
                    trace.name = f"Benchmark · {trace.name}"
                    fig.add_trace(trace)
            fig.update_xaxes(dtick=1, tickformat="d")
            show(fig, f"country_trend_{metric}", h=330)
        if add_benchmark and benchmark.empty:
            st.caption(
                "The UK/EU benchmark needs the United Kingdom and at least one EU member "
                "in the current global filters."
            )

    st.divider()
    _chart_heading(
        "Elective-wait trajectory by pandemic phase",
        "Phase averages are drawn from the selected regions and selected time window.",
    )
    if not filtered_master.empty:
        phase = (
            filtered_master.groupby("pandemic_phase", as_index=False, observed=True)
            .agg(
                elective_wait_weeks=("elective_wait_weeks", "mean"),
                CSI=("CSI", "mean"),
                vacancy_rate_pct=("vacancy_rate_pct", "mean"),
            )
        )
        phase["pandemic_phase"] = pd.Categorical(
            phase["pandemic_phase"], categories=engine.PHASE_ORDER, ordered=True
        )
        phase = phase.sort_values("pandemic_phase")
        fig = px.line(
            phase,
            x="pandemic_phase",
            y="elective_wait_weeks",
            markers=True,
            labels={"pandemic_phase": "Pandemic phase", "elective_wait_weeks": "Wait (weeks)"},
        )
        show(fig, "pandemic_phase_wait", h=340, legend=False)
    else:
        st.info("No pandemic-phase observations match these filters.")

    st.markdown("#### Post-pandemic recovery by region")
    if not filtered_profile.empty:
        recovery = filtered_profile.sort_values("elective_wait_recovery_pct").head(25)
        fig = px.bar(
            recovery,
            x="elective_wait_recovery_pct",
            y="system_name",
            orientation="h",
            color="elective_wait_recovery_pct",
            color_continuous_scale=[[0, "#D92D4C"], [0.5, "#E2A400"], [1, "#22A06B"]],
            hover_data=["country_name", "CSI", "elective_wait_weeks"],
            labels={
                "elective_wait_recovery_pct": "Wait reduction from acute to post-pandemic (%)",
                "system_name": "Region",
            },
        )
        fig.update_layout(yaxis=dict(title="", categoryorder="total descending"))
        show(fig, "pandemic_recovery_regions", h=max(400, len(recovery) * 24), legend=False)
    else:
        st.info("No region profiles match these filters.")


def _disease_trends_tab(
    data: dict,
    filtered_master: pd.DataFrame,
    master: pd.DataFrame,
) -> None:
    st.markdown("### Disease demand tracker")
    st.caption(
        "Annual WHO-region averages from synthetic records. They are exploratory signals, "
        "not real-world disease burden."
    )
    disease_label = st.selectbox("Measure", list(DISEASE_METRICS), key="disease_metric")
    disease_column = DISEASE_METRICS[disease_label]
    if len(filtered_master) == len(master):
        disease = data["who_yearly"][["who_region", "year", disease_column]].copy()
    else:
        disease = filtered_master.groupby(
            ["who_region", "year"], as_index=False, observed=True
        )[disease_column].mean()
    if disease.empty:
        st.info("No disease observations match the selected filters and time window.")
        return
    _chart_heading(
        disease_label,
        "Trend lines show yearly averages by WHO region for the selected systems.",
    )
    fig = px.line(
        disease,
        x="year",
        y=disease_column,
        color="who_region",
        color_discrete_sequence=PALETTE,
        markers=True,
        labels={"year": "Year", disease_column: disease_label, "who_region": "WHO region"},
    )
    fig.update_xaxes(dtick=1, tickformat="d")
    show(fig, "disease_trend", h=440)


def _investigation_text(category: str) -> str:
    prompts = {
        "Capacity Optimization": "Review ICU and bed capacity, emergency flow, and mutual-aid options.",
        "Workforce Retention": "Review vacancy, burnout, recruitment, retention, and shift patterns.",
        "Efficiency-Based Allocation": "Compare spending and elective throughput within the income tier; review waiting-list processes.",
        "Continuous Improvement": "Document lower-strain practices and assess whether they transfer to similar regions.",
    }
    return " ".join(
        prompts.get(item.strip(), "Review local operating context and validate the signal.")
        for item in category.split("+")
    )


def _investigation_flags_tab(profile: pd.DataFrame) -> None:
    st.markdown("### Investigation flags")
    st.info(
        "Exploratory screening tool: Flags simulated regions showing statistical strain or "
        "slow post-pandemic recovery to prompt deeper investigation—not live clinical directives."
    )
    selected_priority = st.radio(
        "Filter flags",
        ["All", "Critical Priority", "High Priority", "Medium Priority"],
        horizontal=True,
        key="flag_priority",
    )
    query = st.text_input("Search by region or country", key="flag_search")
    flags = profile.copy()
    if selected_priority != "All":
        flags = flags.loc[flags["Priority_Level"] == selected_priority]
    if query.strip():
        mask = (
            flags["system_name"].str.contains(query.strip(), case=False, na=False)
            | flags["country_name"].str.contains(query.strip(), case=False, na=False)
        )
        flags = flags.loc[mask]

    flags["Suggested Investigation Areas"] = flags["Intervention_Category"].map(
        _investigation_text
    )
    flags = flags.rename(
        columns={
            "system_name": "Region",
            "country_name": "Country",
            "CSI": "Strain Score",
            "elective_wait_recovery_pct": "Post-COVID Wait Recovery %",
            "Priority_Level": "Flag Level",
            "Intervention_Category": "Focus Area",
        }
    )
    columns = [
        "Region",
        "Country",
        "Strain Score",
        "Post-COVID Wait Recovery %",
        "Flag Level",
        "Focus Area",
        "Suggested Investigation Areas",
    ]
    st.caption(f"{len(flags)} simulated regions match this screening view.")
    st.dataframe(
        flags[columns].sort_values(
            ["Strain Score", "Region"], ascending=[False, True]
        ),
        width="stretch",
        hide_index=True,
    )
    st.download_button(
        "Download Flags CSV",
        flags[columns].to_csv(index=False).encode("utf-8"),
        file_name="healthpulse_investigation_flags.csv",
        mime="text/csv",
    )


def _load_simulator_baseline(selected_name: str, master: pd.DataFrame) -> None:
    row = _get_latest_record(master, selected_name)
    for feature, _ in MODEL_NUMERIC_INPUTS + MODEL_CATEGORICAL_INPUTS:
        st.session_state[f"sim_{feature}"] = row[feature]


def _apply_wait_preset(
    preset: str,
    baseline: pd.Series,
    ranges: dict,
) -> None:
    values = {feature: float(baseline[feature]) for feature, _ in MODEL_NUMERIC_INPUTS}
    categorical = {feature: baseline[feature] for feature, _ in MODEL_CATEGORICAL_INPUTS}
    if preset in {"Staffing reinforcement", "Balanced improvement"}:
        values["doctors_per_1000"] *= 1.1
        values["nurses_per_1000"] *= 1.1
        values["vacancy_rate_pct"] *= 0.8
        values["burnout_index"] *= 0.85
    if preset in {"Capacity relief", "Balanced improvement"}:
        values["beds_per_1000"] *= 1.1
        values["icu_occupancy_pct"] *= 0.9
        values["ed_4hr_pct"] = min(100.0, values["ed_4hr_pct"] + 7.0)
    for feature, value in values.items():
        low, high = ranges[feature]
        st.session_state[f"sim_{feature}"] = _safe_value(value, low, high)
    for feature, value in categorical.items():
        st.session_state[f"sim_{feature}"] = value


def _wait_time_simulator_tab(data: dict, profile: pd.DataFrame, master: pd.DataFrame) -> None:
    st.markdown("### Test a hypothetical elective-wait scenario")
    st.caption(
        "The model estimates patterns in the synthetic dataset. Changing a control is a scenario, not a forecast of real service outcomes."
    )
    regions = sorted(profile["system_name"].dropna().unique().tolist())
    if not regions:
        st.info("No regions match the selected filters.")
        return
    default_name = "United Kingdom Region 05"
    default_index = regions.index(default_name) if default_name in regions else 0
    baseline_key = "sim_baseline_region"
    if st.session_state.get(baseline_key) not in regions:
        st.session_state[baseline_key] = regions[default_index]
    selected_region = st.selectbox(
        "Load Baseline From Region",
        regions,
        key=baseline_key,
    )
    baseline = _get_latest_record(master, selected_region)
    ranges = _input_ranges(master)
    controls, results = st.columns([1, 1.25], gap="large")
    input_values = {}
    with controls.container(border=True):
        st.markdown("#### Scenario inputs")
        if st.button("Load region baseline", width="stretch"):
            _load_simulator_baseline(selected_region, master)
        preset_columns = st.columns(2)
        for column, preset in zip(
            preset_columns + preset_columns,
            ["Baseline", "Staffing reinforcement", "Capacity relief", "Balanced improvement"],
        ):
            column.button(
                preset,
                width="stretch",
                key=f"wait_preset_{preset}",
                on_click=_apply_wait_preset,
                args=(preset, baseline, ranges),
            )
        for group_label, features in [
            ("Staffing", MODEL_NUMERIC_INPUTS[4:]),
            ("Capacity and spending", MODEL_NUMERIC_INPUTS[:4]),
        ]:
            st.markdown(f"**{group_label}**")
            for feature, label in features:
                low, high = ranges[feature]
                state_key = f"sim_{feature}"
                if state_key not in st.session_state:
                    st.session_state[state_key] = float(baseline[feature])
                initial = _safe_value(st.session_state[state_key], low, high)
                if initial != st.session_state[state_key]:
                    st.session_state[state_key] = initial
                input_values[feature] = st.slider(
                    label,
                    min_value=float(low),
                    max_value=float(high),
                    step=max((high - low) / 100.0, 0.01),
                    key=state_key,
                )
        st.markdown("**Scenario context**")
        for feature, label in MODEL_CATEGORICAL_INPUTS:
            options = sorted(master[feature].dropna().unique().tolist())
            state_key = f"sim_{feature}"
            initial = st.session_state.get(state_key, baseline[feature])
            if initial not in options:
                initial = baseline[feature]
            st.session_state[state_key] = initial
            input_values[feature] = st.selectbox(label, options, key=state_key)

    model = data["model_pipeline"]
    baseline_inputs = {
        feature: baseline[feature]
        for feature, _ in MODEL_NUMERIC_INPUTS + MODEL_CATEGORICAL_INPUTS
    }
    baseline_prediction = engine.predict_elective_wait(model, **baseline_inputs)
    scenario_prediction = engine.predict_elective_wait(model, **input_values)
    change = scenario_prediction - baseline_prediction
    with results.container(border=True):
        st.markdown("#### Baseline vs. scenario")
        comparison = st.columns(3)
        comparison[0].metric("Baseline wait", f"{baseline_prediction:.1f} weeks")
        comparison[1].metric("Scenario wait", f"{scenario_prediction:.1f} weeks")
        comparison[2].metric(
            "Change",
            f"{change:+.1f} weeks",
            delta=f"{change:+.1f} weeks",
            delta_color="inverse",
        )
        st.caption(
            f"Baseline: {selected_region}, latest selected quarter "
            f"({int(baseline['year'])} Q{int(baseline['quarter'])}). "
            "Predictions reflect patterns in synthetic competition data, not a real forecast."
        )
        fig = px.bar(
            pd.DataFrame(
                {"Scenario": ["Baseline", "Adjusted"], "Predicted wait (weeks)": [baseline_prediction, scenario_prediction]}
            ),
            x="Predicted wait (weeks)",
            y="Scenario",
            orientation="h",
            color="Scenario",
            color_discrete_map={"Baseline": MUTED, "Adjusted": TEAL},
            text_auto=".1f",
        )
        show(fig, "wait_simulator_comparison", h=210, legend=False)
        with st.expander("Chronological holdout checks and feature drivers"):
            metrics = data["ml_metrics"]
            metric_cols = st.columns(3)
            metric_cols[0].metric("MAE", f"{metrics['rf_mae']:.2f} weeks")
            metric_cols[1].metric("R²", f"{metrics['rf_r2']:.3f}")
            metric_cols[2].metric(
                "Chronological holdout",
                f"{metrics['train_rows']:,} train / {metrics['test_rows']:,} test rows",
            )
            st.caption(
                f"Baseline MAE: {metrics['baseline_mae']:.2f} weeks. "
                "Trained through 2022 and tested on 2023–2024. Predictions reflect "
                "patterns in the synthetic competition dataset."
            )
            importance = data["feature_importance"].head(10).sort_values("Importance")
            fig = px.bar(
                importance,
                x="Importance",
                y="Feature",
                orientation="h",
                labels={"Importance": "Relative importance", "Feature": ""},
                color_discrete_sequence=[TEAL],
            )
            show(fig, "wait_simulator_feature_importance", h=320)


def _finding_card(item: dict) -> str:
    return (
        f'<div class="finding"><span class="f-tag">{item["tag"]}</span>'
        f'<div class="f-head">{item["headline"]}</div>'
        f'<div class="f-evid">{item["evidence"]}</div>'
        f'<div class="f-act"><b>Do next:</b> {item["action"]}</div></div>'
    )


def _findings_panel(data: dict, profile: pd.DataFrame, master: pd.DataFrame) -> None:
    st.markdown("### Key findings and recommended actions")
    st.caption(
        "Calculated from your selected regions and time window. They update when you change a filter."
    )
    findings = insights.compute_findings(
        profile, data["system_profile"], master,
        data["feature_importance"], data["ml_metrics"], STRAIN_DRIVERS,
    )
    if not findings:
        st.info("No regions match the selected filters.")
        return
    lead, more = findings[:3], findings[3:]
    for column, item in zip(st.columns(len(lead)), lead):
        column.markdown(_finding_card(item), unsafe_allow_html=True)
    with st.expander("More findings and the prioritised action plan"):
        if more:
            for column, item in zip(st.columns(len(more)), more):
                column.markdown(_finding_card(item), unsafe_allow_html=True)
        st.markdown("**Which regions to act on first, and how**")
        st.dataframe(
            insights.action_plan(profile), hide_index=True, width="stretch",
            column_config={
                "People (M)": st.column_config.NumberColumn(format="%.1f"),
                "Avg strain": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.0f"),
            },
        )
        st.caption("Flags come from the engine's triage rules. See Compare regions for the region-level list.")


def _money(value: float) -> str:
    for limit, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if abs(value) >= limit:
            return f"USD {value / limit:,.1f}{suffix}"
    return f"USD {value:,.0f}"


def _fmt_wait_change(value: float, unit: str = "") -> str:
    if np.isnan(value):
        return "n/a"
    if abs(value) < 0.005:
        return "≈ 0" + unit
    return f"{value:+.2f}{unit}"


def _apply_sdg_preset() -> None:
    waste_value, buffer_value, energy_value = {
        "Baseline assumptions": (35, 35, 18),
        "Waste reduction focus": (60, 35, 18),
        "Resilience and energy focus": (45, 60, 35),
    }[st.session_state["supply_assumption_preset"]]
    st.session_state["supply_waste_reduction"] = waste_value
    st.session_state["supply_buffer_days"] = buffer_value
    st.session_state["supply_energy_gain"] = energy_value


def _sdg12_tab(data: dict, profile: pd.DataFrame, master: pd.DataFrame) -> None:
    st.markdown("### SDG 12: supply availability, waste and sustainability")
    st.markdown(
        '<div class="note"><b>Observed vs. assumed.</b> Strain, spending, staffing and bed capacity come '
        'from the competition dataset. The dataset has no inventory, procurement, stockout or energy '
        'records, so waste, buffer-stock and energy figures are modelled from the assumptions on the left '
        'and shown as conservative, base and optimistic cases. They are not observed savings.</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    strained = profile.loc[profile["CSI"] > 50]
    region_count = len(strained)
    if region_count == 0:
        st.info("No filtered regions exceed a strain score of 50. Change the filters to explore a different set.")
        return
    existing_beds = float((strained["beds_per_1000"] * strained["population_thousands"]).sum())
    top = st.columns(4)
    top[0].metric("High-strain regions (CSI > 50)", f"{region_count}")
    top[1].metric("People covered", f"{strained['population_thousands'].sum() / 1000:,.1f} M")
    top[2].metric("Avg. strain score", f"{strained['CSI'].mean():.1f} / 100")
    top[3].metric("Avg. elective wait", f"{strained['elective_wait_weeks'].mean():.1f} weeks")

    controls, results = st.columns([1, 1.45], gap="large")
    with controls.container(border=True):
        st.markdown("#### Assumptions you can change")
        st.selectbox(
            "Scenario preset",
            ["Baseline assumptions", "Waste reduction focus", "Resilience and energy focus"],
            key="supply_assumption_preset",
            on_change=_apply_sdg_preset,
        )
        for _key, _val in (("supply_waste_reduction", 35), ("supply_buffer_days", 35), ("supply_energy_gain", 18)):
            st.session_state.setdefault(_key, _val)
        st.markdown("**Inventory and waste**")
        supply_share = st.slider(
            "Medical supplies as a share of health spend (%)", 1, 30, 12, 1, key="supply_share",
            help="Assumed. Applied to each region's observed spend per person times its population "
                 "(spend per person is treated as an annual figure).",
        )
        waste_rate = st.slider("Share of inventory wasted today (%)", 0, 40, 12, 1, key="supply_waste")
        waste_reduction = st.slider("Waste reduction achieved (%)", min_value=0, max_value=80, step=1, key="supply_waste_reduction")
        base_buffer = st.slider("Current buffer stock (days)", 1, 90, 21, 1, key="supply_base_buffer")
        scen_buffer = st.slider("Scenario buffer stock (days)", min_value=1, max_value=180, step=1, key="supply_buffer_days")
        stockout = st.slider("Baseline stockout risk (%)", 0, 50, 10, 1, key="supply_stockout_risk")
        st.markdown("**Energy**")
        energy_use = st.slider("Facility energy use per region (MWh/yr)", 100, 50000, 8000, 100, key="supply_energy_use")
        energy_gain = st.slider("Energy-efficiency gain (%)", min_value=0, max_value=50, step=1, key="supply_energy_gain")
        carbon = st.slider("Grid carbon intensity (kg CO₂e/kWh)", 0.0, 1.5, 0.40, 0.01, key="supply_carbon_factor")
        st.markdown("**Reinvest savings into capacity**")
        reinvest = st.slider("Share of waste savings reinvested in beds (%)", 0, 100, 50, 5, key="sdg_reinvest")
        bed_cost = st.number_input(
            "Annual cost of one extra staffed bed (USD)", min_value=10_000, max_value=2_000_000,
            value=100_000, step=10_000, key="sdg_bed_cost",
        )

    total_inventory = float(
        (strained["health_spend_per_capita_usd"] * strained["population_thousands"] * 1000).sum()
    ) * supply_share / 100
    curve = insights.bed_response_curve(data["model_pipeline"], master, strained["system_id"])
    cases = {"Conservative": 0.5, "Base": 1.0, "Optimistic": 1.5}
    outcomes = {}
    for name, factor in cases.items():
        out = insights.sdg12_outcomes(
            region_count, total_inventory, waste_rate, min(100.0, waste_reduction * factor),
            base_buffer, scen_buffer, stockout, energy_use, min(100.0, energy_gain * factor),
            carbon, bed_cost, reinvest / 100,
        )
        out["bed_pct"] = out["beds_funded"] / existing_beds * 100 if existing_beds > 0 else 0.0
        if len(curve):
            used = min(out["bed_pct"], float(curve["bed_increase_pct"].max()))
            out["wait_change"] = insights.wait_at(curve, used) - insights.wait_at(curve, 0)
        else:
            out["wait_change"] = float("nan")
        outcomes[name] = out

    base_out = outcomes["Base"]
    with results.container(border=True):
        st.markdown("#### Modelled impact in the high-strain regions (base case)")
        cards = st.columns(2)
        cards[0].metric("Waste cost avoided", _money(base_out["waste_avoided"]))
        cards[1].metric("Extra staffed beds funded", f"{base_out['beds_funded']:,.0f}",
                        delta=f"{base_out['bed_pct']:+.1f}% bed capacity")
        cards[0].metric("Predicted elective-wait change", _fmt_wait_change(base_out["wait_change"], " weeks"))
        cards[1].metric("Emissions avoided", f"{base_out['emissions']:,.0f} tCO₂e",
                        delta=f"{base_out['energy_saved']:,.0f} MWh saved")

        table = pd.DataFrame({
            name: {
                "Waste cost avoided (USD)": f"{o['waste_avoided']:,.0f}",
                "Extra staffed beds funded": f"{o['beds_funded']:,.0f}",
                "Bed capacity increase": f"{o['bed_pct']:.1f}%",
                "Predicted wait change (weeks)": _fmt_wait_change(o["wait_change"]),
                "Stockout-risk reduction (pp)": f"{o['risk_reduction_pp']:.1f}",
                "Energy saved (MWh)": f"{o['energy_saved']:,.0f}",
                "Emissions avoided (tCO₂e)": f"{o['emissions']:,.0f}",
                "Extra buffer working capital (USD)": f"{o['working_capital']:,.0f}",
            }
            for name, o in outcomes.items()
        })
        st.dataframe(table, width="stretch")
        st.caption("Conservative and optimistic cases scale the waste-reduction and energy-gain assumptions by 0.5x and 1.5x.")

        if len(curve):
            _chart_heading(
                "From waste savings to shorter waits",
                "Model-estimated average elective wait in the high-strain regions as bed capacity grows. "
                "Markers show where each case lands.",
            )
            fig = go.Figure()
            fig.add_scatter(
                x=curve["bed_increase_pct"], y=curve["predicted_wait"], mode="lines",
                name="Model estimate", line=dict(color=TEAL, width=3),
            )
            marker_colors = {"Conservative": MUTED, "Base": NAVY, "Optimistic": "#22A06B"}
            for name, o in outcomes.items():
                used = min(o["bed_pct"], float(curve["bed_increase_pct"].max()))
                fig.add_scatter(
                    x=[used], y=[insights.wait_at(curve, used)], mode="markers", name=name,
                    marker=dict(size=13, color=marker_colors[name], line=dict(width=2, color="#FFFFFF")),
                )
            fig.update_xaxes(title="Bed capacity increase (%)")
            fig.update_yaxes(title="Predicted avg. elective wait (weeks)")
            show(fig, "sdg12_bed_response", h=340, unified=False)
            st.caption(
                "The curve comes from the random-forest model fitted to synthetic data, so it shows direction "
                "and relative size, not a forecast. Where the curve is flat, the model sees little benefit "
                "from beds alone."
            )
    st.caption(
        "Stockout-risk reduction assumes risk falls in proportion to extra buffer days. "
        "This is a simplifying assumption, not a validated supply model."
    )


def _about_tab() -> None:
    st.markdown("### About HealthPulse AI")
    st.markdown(
        "HealthPulse AI is an exploratory hackathon dashboard for comparing simulated "
        "health-system capacity, strain, workforce, recovery, and disease patterns. "
        "It is intended to make patterns easier to inspect and questions easier to ask. "
        "The SDG 12 tab connects strain to supply availability, waste and energy use, and shows how "
        "reinvested savings could add patient capacity."
    )
    st.markdown(
        '<div class="note"><b>Scope.</b> Competition performance data is synthetic. '
        'The elective-wait estimator learns patterns from that data; supply, stockout, '
        'and energy outputs use assumed inputs. Nothing here is a real-world forecast or '
        'direction for clinical, staffing, purchasing, or procurement decisions.</div>',
        unsafe_allow_html=True,
    )
    left, right = st.columns(2)
    with left:
        _chart_heading("Measures used in the dashboard", "Definitions follow the source data and engine calculations.")
        st.dataframe(
            pd.DataFrame(
                [
                    ("CSI", "Mean of six min-max-normalized capacity, access, workforce and burnout measures (0–100)."),
                    ("Elective wait", "Average weeks waited for planned treatment."),
                    ("ICU occupancy", "Reported percentage of ICU capacity occupied."),
                    ("Staff vacancy", "Reported share of health-system roles vacant."),
                    ("Efficiency score", "Within-income-tier score derived from spending and elective wait z-scores."),
                    ("Disease measures", "Synthetic prevalence or incidence fields grouped by WHO region and year."),
                ],
                columns=["Measure", "How to read it"],
            ),
            hide_index=True,
            width="stretch",
        )
    with right:
        _chart_heading("Data sources and limits", "The dashboard does not invent missing observations.")
        st.markdown(
            "- `country.csv`, `date.csv`, `health_system.csv`, `workforce.csv`, and `fact_health_performance.csv`.\n"
            "- 212 simulated systems with quarterly observations from 2018 through 2024.\n"
            "- There is no monthly observation series or bed-occupancy field; beds per 1,000 is a capacity measure, not occupancy.\n"
            "- The competition files contain no inventory, procurement, stockout, or facility-energy records. Scenario outputs are illustrative assumptions."
        )


def _scenario_lab_tab(data: dict, profile: pd.DataFrame, master: pd.DataFrame) -> None:
    _wait_time_simulator_tab(data, profile, master)


def _open_dashboard() -> None:
    st.session_state["entered"] = True
    st.query_params["page"] = "dashboard"


def _go_home() -> None:
    st.session_state["entered"] = False
    if "page" in st.query_params:
        del st.query_params["page"]


def _landing_stats(data: dict) -> dict:
    profile = data["system_profile"]
    dates = pd.to_datetime(data["master_df"]["quarter_start_date"])
    return {
        "regions": f"{len(profile):,}",
        "years": f"{dates.max().year - dates.min().year + 1} years",
        "high_strain": f"{int((profile['CSI'] > 50).sum())}",
        "people_m": float(profile["population_thousands"].sum() / 1000),
    }


def main() -> None:
    st.set_page_config(page_title=PAGE_TITLE, layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(EXTRA_CSS, unsafe_allow_html=True)
    if "entered" not in st.session_state:
        st.session_state["entered"] = st.query_params.get("page") == "dashboard"
    if not st.session_state["entered"]:
        with st.spinner("Loading the data..."):
            landing_data = get_dashboard_data()
        landing.render(_open_dashboard, _landing_stats(landing_data))
        return
    data = get_dashboard_data()
    master = data["master_df"]
    profile = data["system_profile"]
    st.sidebar.button("← Back to home", on_click=_go_home, width="stretch", key="home_btn")
    filters = _sidebar_filters(master)
    selections = filters["selections"]
    start, end = filters["start"], filters["end"]
    selected_profile = _apply_filters(profile, selections)
    selected_master = _apply_filters(master, selections)
    filtered_master = selected_master
    if start is not None and end is not None:
        dates = pd.to_datetime(filtered_master["quarter_start_date"])
        filtered_master = filtered_master.loc[(dates >= start) & (dates <= end)]
    filtered_profile = selected_profile

    st.markdown(
        f'<div class="hero"><div><span class="eyebrow">Hackathon demo · Health Track · SDG 12 · synthetic data</span>'
        f'<h1>{PAGE_TITLE}</h1><p>{SUBTITLE}. Synthetic data for demonstration, '
        f'not for real clinical or procurement decisions.</p></div>'
        f'<div class="hero-meta">Viewing<br><b>{start:%b %Y} – {end:%b %Y}</b><br>'
        f'{len(filtered_profile)} of {len(profile)} simulated regions</div></div>',
        unsafe_allow_html=True,
    )
    active_filter_count = sum(bool(selections[column]) for _, column, _ in FILTERS)
    st.sidebar.markdown(
        f'<div class="explorer-count">Showing {len(filtered_profile)} of {len(profile)} regions'
        f'<span>{active_filter_count} filter groups active · {start:%b %Y} to {end:%b %Y}</span></div>',
        unsafe_allow_html=True,
    )
    st.sidebar.markdown(
        '<div class="explorer-note"><b>Demo data.</b> These records are simulated. '
        'Use patterns to guide investigation, not real clinical or procurement decisions.</div>',
        unsafe_allow_html=True,
    )

    _render_kpis(selected_master, end)
    st.caption(
        f"12-month KPI comparisons use the selected systems up to {end:%b %Y}; "
        f"{len(filtered_master):,} quarterly observations fall inside the chosen window."
    )

    tabs = st.tabs(
        [
            "Overview",
            "Compare regions",
            "Pandemic recovery",
            "Disease trends",
            "Scenario lab",
            "SDG 12: Supply & waste",
            "About",
        ]
    )
    with tabs[0]:
        _findings_panel(data, filtered_profile, filtered_master)
        _overview_tab(filtered_profile, filtered_master)
    with tabs[1]:
        _region_inspector_tab(data, filtered_profile, filtered_master)
        st.divider()
        with st.expander("Investigation flags and downloadable review list"):
            _investigation_flags_tab(filtered_profile)
    with tabs[2]:
        _pandemic_recovery_tab(data, filtered_master, master, filtered_profile)
    with tabs[3]:
        _disease_trends_tab(data, filtered_master, master)
    with tabs[4]:
        _scenario_lab_tab(data, filtered_profile, filtered_master)
    with tabs[5]:
        _sdg12_tab(data, filtered_profile, filtered_master)
    with tabs[6]:
        _about_tab()

    st.divider()
    st.caption(f"{engine.SYNTHETIC_FOOTER} {FOOTER_NOTE}")


if __name__ == "__main__":
    main()
