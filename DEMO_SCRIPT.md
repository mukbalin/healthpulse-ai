# HealthPulse AI: Live Demo Script

**Suggested length:** 3-4 minutes  
**Goal:** Show how the dashboard helps a user explore simulated strain and test hypotheses, while making clear what is observed and what is assumed.

## Before the demo

- Start the app and confirm the landing page and dashboard load.
- Use the deployed URL for judges; do not present `localhost` as a public demo link.
- Keep the global filters on **All data** for the first pass.
- Say “simulated” when describing performance or workforce results.
- Do not describe the wait-time estimate or SDG 12 scenario as a real forecast or measured saving.

## Opening (about 20 seconds)

> “HealthPulse AI is a hackathon exploration tool for simulated health-system regions. It brings capacity, elective waits, staffing, and pandemic recovery into one place so users can see where a pattern may deserve a closer look. The supply and energy section is different: those figures come from assumptions, because the dataset does not include inventory or facility-energy records.”

## Walkthrough

### 1. Start at the landing page (about 20 seconds)

Point out the purpose and the synthetic-data notice. Select **Open the dashboard**.

> “The landing page explains what the tool can and cannot tell us before anyone interprets a chart.”

### 2. Overview: find a pattern (about 40 seconds)

On **Overview**, show the live KPI cards, one key finding, the region ranking, and the spending-versus-wait scatter plot. Change the ranking selector or Top-N slider. If time permits, open the quarterly heatmap.

> “The ranking is a way to choose where to investigate, not an instruction to intervene. The scatter plot lets us compare spending and waits while checking staffing and beds on hover.”

### 3. Compare regions: inspect the drivers (about 35 seconds)

Open **Compare regions**, select a region, and point to its scorecard, six normalized strain components, and quarterly timeline.

> “The strain score combines six scaled indicators. This breakdown helps us ask which measures contribute to a region's relative score; it does not identify a cause.”

### 4. Pandemic recovery and disease trends (about 40 seconds)

Open **Pandemic recovery**. Show the country selector and the optional UK-versus-EU-member benchmark, then point to the phase trajectory. Open **Disease trends** and change the measure selector.

> “These are descriptive averages of simulated records. They show how the scenario behaves over time; they are not estimates of actual national performance or disease burden.”

### 5. Scenario lab: test a hypothetical change (about 45 seconds)

Open **Scenario lab**, keep or select the baseline region, and choose a preset such as **Staffing reinforcement**. Compare the baseline and scenario estimates. Expand the holdout metrics.

> “The estimator is trained on synthetic data through 2022 and tested on 2023-2024. Its holdout MAE is about 2.95 weeks versus 3.15 weeks for a simple baseline, and its R-squared is about 0.03. That is a modest result, so this is a scenario illustration, not a reliable service forecast.”

### 6. SDG 12: distinguish assumptions from evidence (about 45 seconds)

Open **SDG 12: Supply & waste**. Point to the notice, then adjust waste reduction or energy efficiency and show the results changing.

> “This section connects responsible consumption and sustainability to capacity as a scenario. The dataset has no measured inventory, stockout, or energy records. These outputs are consequences of the inputs we choose, not savings the project has observed.”

### 7. Close (about 15 seconds)

> “The value today is a clear way to explore questions and identify what evidence would be needed next. To use an approach like this operationally, the next step would be to validate the measures and assumptions with real, appropriately governed local data and the teams responsible for care and procurement.”

## Short pitch (about 30 seconds)

> “HealthPulse AI is an interactive hackathon demo that helps users explore simulated health-system capacity, waiting times, staffing, and pandemic recovery across fictional regions. It combines those indicators into an explainable relative strain score, makes patterns easy to inspect, and lets users test hypothetical wait-time and supply-and-energy scenarios. The dataset's performance measures are synthetic, and supply-chain outputs are assumption-based, so the tool is designed to prompt investigation rather than make clinical or procurement decisions.”

## Likely questions

**Are these actual health-system results?**  
No. The performance, workforce, and spending measures are synthetic. Country names and groupings provide context, but the simulated results should not be cited as real-world statistics.

**Does CSI diagnose which system is failing?**  
No. It is an exploratory composite of six normalized measures. It helps compare regions within this dataset; it is not clinically validated and does not establish cause.

**Can the wait-time simulator tell a hospital what will happen if it hires more staff?**  
No. It estimates patterns learned from synthetic data, has low holdout explanatory fit, and is not externally validated. It should not be used as an operational forecast.

**Are the supply and carbon savings measured?**  
No. They are calculated from editable assumptions. The dataset contains no inventory, procurement, stockout, facility-energy, or emissions measurements.

**What would be needed for practical use?**  
Validated, current local data with clear definitions and governance; evaluation with operational and clinical stakeholders; external model validation; and measured inventory, stockout, energy, and emissions inputs for the supply scenarios.
