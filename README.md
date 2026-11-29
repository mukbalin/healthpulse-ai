# HealthPulse AI

HealthPulse AI is an interactive hackathon demonstration for exploring simulated health-system capacity, pandemic recovery, workforce pressure, and illustrative supply-and-energy scenarios.

> **Scope:** This project uses synthetic health-system performance, workforce, and spending data. Supply, stockout, and energy results are calculated from user-set assumptions because the supplied data has no inventory, procurement, stockout, or facility-energy records. The dashboard is for exploration and discussion, not for real clinical, staffing, purchasing, or procurement decisions.

## At a glance

- 212 fictional health-system regions across 32 named countries.
- Quarterly performance observations from 2018 Q1 through 2024 Q4.
- Annual workforce survey observations.
- Interactive filters, charts, downloadable investigation flags, and scenario controls.
- A Random Forest elective-wait estimator evaluated on later years of the synthetic dataset.
- An optional CSV upload for exploring a user's own region-level data.

Country names and some reference attributes make the scenario easier to navigate; the health-system regions and performance figures are simulated. Do not cite dashboard values as real-world statistics.

## Explore the dashboard

The app opens with a short guide explaining what the dashboard can and cannot tell you. Select **Open the dashboard** to explore. The dashboard uses short prompts and plain-language descriptions to help you choose a view, understand the charts, and treat findings as questions to investigate—not instructions.

Use the sidebar to choose a world region, income group, or country. Less-used filters are under **More filters**. Choose a ready-made time period or set a custom quarter range. Leave filters blank to include everything, or select **Show all regions and dates** to reset them.

| Section | What you can explore |
| --- | --- |
| **Overview** | Read simple notes about patterns, rank regions by strain, waiting time, or balance within an income group, compare spending with waits, and open the quarterly strain heatmap. |
| **Explore a region** | Pick a region to see its scorecard, six strain measures, timeline, and a searchable review list with a CSV download. |
| **Pandemic timeline** | Compare countries and the UK with the EU-member average, and see how waits changed across pandemic periods. |
| **Health trends** | Compare simulated disease measures across world regions and years. |
| **Try a wait-time change** | Load example values from a region, adjust staffing, capacity, or spending, and compare the model's estimated wait with the baseline. |
| **Supply and energy** | Change assumed waste, stock, energy, and reinvestment inputs to explore example outcomes for regions above the demo review line. |
| **About this demo** | Read what the measures mean, where the data comes from, and what the app should not be used for. When a CSV is uploaded, this becomes **About your data**. |

Investigation flags are screening prompts generated from the app's rules. The list includes a plain-language reason and areas to check, and can be filtered by review level or searched by region or country. These are not clinical directives or validated operational priorities.

### Use your own CSV

Open **Use your own data** in the sidebar and download the CSV template. The file must have one row per region per quarter and include these required columns:

`region`, `country`, `date`, `icu_occupancy_pct`, `beds_per_1000`, `ed_4hr_pct`, `elective_wait_weeks`, `health_spend_per_capita_usd`, `doctors_per_1000`, `nurses_per_1000`, `vacancy_rate_pct`, and `burnout_index`.

The upload must be no larger than 25 MB and contain no more than 50,000 rows. It needs at least 10 regions and observations from 2019 or earlier, 2020–2021, and 2023 or later so the timeline and model holdout can be built. The app checks required values and ranges, and reports rows it drops or duplicate region-quarter records it removes. Optional columns—including income group, WHO region, area type, population, and disease measures—enable additional filters and charts; views that depend on omitted columns may be sparse.

In upload mode, the same scoring and scenario tools use the uploaded data, and strain scores are relative to the uploaded regions. Use aggregated, non-identifying data only; do not upload patient-level or personally identifiable information. The demo CSVs are still needed to run the default demo.

## Data files

Place the five CSV files in the project's root `data/` directory. The engine reads them from there by default.

| File | Contents |
| --- | --- |
| `country.csv` | Country names and grouping/reference attributes. |
| `date.csv` | Quarterly dates and pandemic-phase labels. |
| `health_system.csv` | Fictional health-system regions and area attributes. |
| `workforce.csv` | Annual simulated staffing and workforce-survey measures. |
| `fact_health_performance.csv` | Quarterly simulated capacity, access, disease, and spending measures. |

The supplied dataset documentation is in [`data/Health Track/DATA_DICTIONARY.md`](data/Health%20Track/DATA_DICTIONARY.md). A project analysis is available in [`HealthPulse_Case_Study_Report.md`](HealthPulse_Case_Study_Report.md).

## How the measures work

### Capacity Strain Indicator (CSI)

The engine scales six measures from 0 to 100 within this dataset: ICU occupancy, bed capacity, emergency-department four-hour performance, elective waits, staff vacancies, and burnout. It reverses the direction of beds and emergency four-hour performance so that higher normalized values represent more strain, then averages the six values.

CSI is a relative exploratory composite, not a clinically validated score. Its values depend on the dataset used to calculate the scaling and should not be treated as a universal threshold. The app's investigation rules use CSI above 50 as one flag condition and also consider post-pandemic wait recovery and within-income-tier efficiency.

### Elective-wait estimator

The estimator is a Random Forest trained on 11 synthetic-data inputs: beds per 1,000 people, ICU occupancy, emergency four-hour performance, health spending per person, doctors and nurses per 1,000 people, staff vacancies, burnout, pandemic phase, healthcare model, and area type.

Training uses observations through 2022; the chronological holdout uses 2023-2024. The current recorded holdout results are approximately **2.95 weeks MAE**, compared with **3.15 weeks** for the baseline, and **0.03 R-squared**. This is a modest improvement with low explanatory fit, and the model has not been externally validated. Scenario outputs are demonstrations of learned patterns in synthetic data, not forecasts of real services or proof that changing an input will cause the displayed outcome.

### Supply and energy scenarios

The dataset does not contain inventory, purchasing, stockout, waste, or facility-energy measurements. The SDG 12 section therefore estimates outcomes using explicit assumptions selected in the interface, including supply spending share, waste rate/reduction, buffer-stock days, stockout risk, energy use/efficiency, carbon intensity, and reinvestment in staffed beds.

Outputs such as waste-cost avoided, stockout-risk reduction, energy saved, emissions avoided, and beds funded are model calculations from these inputs. They are not observed savings or validated procurement forecasts. The wait-response curve also depends on the synthetic-data estimator.

## Run locally

Use Python 3.10 or later and run commands from the project root.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local address printed by Streamlit, usually `http://localhost:8501`.

The project root must include `app.py`, `engine.py`, `healthpulse_insights.py`, `landing.py`, and `userdata.py`; the five demo CSVs must be in `data/`. These Python files work together and should be kept in sync. The `engine.py` file is required by the app and must be included in the repository for local or hosted runs.

To check that the data loader and model initialize:

```powershell
python -c "import engine; d=engine.load_and_compute_all(); print('systems:', len(d['system_profile']), 'observations:', len(d['master_df']), 'holdout MAE:', round(d['ml_metrics']['rf_mae'], 3))"
```

Expected data counts are 212 systems and 5,936 quarterly observations. The estimator's holdout result may be displayed with its full precision in the app.

## Deploy to Streamlit Community Cloud

1. Push the complete project to the GitHub repository selected for deployment, including `app.py`, `engine.py`, `healthpulse_insights.py`, `landing.py`, `userdata.py`, `requirements.txt`, and the five CSVs in `data/`.
2. In Streamlit Community Cloud, select that repository and set the main file to `app.py` at the repository root.
3. Wait for the deployment to finish, open the deployed URL, and verify that the landing page and dashboard load. Test at least one chart, the wait-time simulator, and the SDG 12 assumptions panel.

Do not submit a local-only URL as the hosted demo. Confirm the repository contains all required files before relying on a hosted link.

## Project files

- [`app.py`](app.py) - Streamlit application and dashboard interface.
- [`engine.py`](engine.py) - data loading, analytics, model training, and prediction helper.
- [`healthpulse_insights.py`](healthpulse_insights.py) - findings, investigation-plan helpers, and illustrative SDG 12 calculations.
- [`landing.py`](landing.py) - introductory page and navigation into the dashboard.
- [`userdata.py`](userdata.py) - CSV template, upload checks, and conversion of uploaded data.
- [`requirements.txt`](requirements.txt) - Python dependencies.

## Limitations

- Performance, workforce, and spending measures are synthetic; named countries do not make those measures real.
- Health-system regions are fictional, and results are descriptive rather than causal.
- CSI normalization is specific to the included data and is not a validated clinical or operational standard.
- Workforce observations are annual; performance observations are quarterly.
- The wait-time model has a low holdout R-squared and no external validation.
- Supply-chain and sustainability outputs rely on assumptions rather than measured inventory, procurement, stockout, energy, or emissions data.
- Validate any real-world idea with current local data and responsible operational, clinical, workforce, and procurement owners.

## License and attribution

No project license or external data-source attribution is declared in this repository. Add the required competition and dataset attribution, and confirm applicable reuse terms, before publishing or redistributing the project.
