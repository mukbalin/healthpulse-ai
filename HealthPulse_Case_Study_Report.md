# HealthPulse AI
## Healthcare Capacity, Supplies and Waste — Track 1: Health

### Executive summary

This report analyses the fictional health-system regions in the HealthPulse AI
training dataset. All performance, workforce, and spending values are synthetic;
they are not evidence about real countries or health services.

1. **The pandemic coincided with a clear capacity shock in this scenario.**
   Mean ICU occupancy across system-region-quarter observations rose from 72.3%
   in the pre-pandemic phase to 81.8% in the acute phase (+9.5 percentage
   points), then averaged 72.2% post-pandemic. Mean emergency-department
   four-hour performance reached its lowest quarterly value at 64.6% in 2022
   Q3.
2. **Elective waits were higher in 2021 than in 2019 across every country.**
   The system-region-weighted mean rose from 9.02 to 16.98 weeks (+7.96 weeks,
   or 88.3%). Of 32 country comparisons, 6 rose by under 5 weeks, 15 by 5 to
   under 10 weeks, 10 by 10 to under 15 weeks, and 1 by 15 weeks or more.
3. **The UK’s scenario recovery differed from the EU-member average.**
   Across the seven annual observations, country-equal mean spending per person
   was $4,781 in the UK versus $5,537 for EU members. Mean elective waits were
   similar over the full period (12.52 versus 12.77 weeks), but in 2024 the UK
   average was 15.49 weeks versus 11.49 for EU members. The UK’s full-period
   mean vacancy rate was also higher (12.95% versus 7.82%).
4. **Workforce pressure peaked in 2022 in the scenario.**
   Mean burnout was 72.26 on a 0–100 index in 2022. Across 1,484 system-year
   observations, vacancy rate and burnout had a positive Pearson correlation
   (r = 0.58). This is an association, not evidence that vacancies caused
   burnout or vice versa.
5. **Some recorded disease measures returned close to baseline while others
   continued to rise.** Mean respiratory-illness consultation share was 8.88%
   pre-pandemic, peaked at 10.69% in the acute phase, and averaged 8.86%
   post-pandemic. In contrast, mean cardiovascular and diabetes prevalence
   across WHO-region series rose between 2018 and 2024. These synthetic trends
   should not be read as real-world disease estimates.

### Detailed analysis

#### Pandemic shock

| Pandemic phase | Mean ICU occupancy | Mean ED within four hours | Respiratory consultations |
|---|---:|---:|---:|
| Pre-Pandemic | 72.31% | 81.09% | 8.88% |
| Acute Pandemic | 81.81% | 77.43% | 10.69% |
| Recovery | 76.28% | 65.09% | 9.38% |
| Post-Pandemic | 72.15% | 70.28% | 8.86% |

The largest country-level ICU increase from pre-pandemic to acute-phase
averages was Egypt (+19.86 percentage points), followed by Nigeria (+18.35)
and the Netherlands (+17.05). The ED four-hour measure was lowest in 2022 Q3
(64.64%) and highest in 2020 Q2 (83.50%) when averaging the 212 fictional
system regions. The pandemic phases are scenario labels; these comparisons do
not identify causes.

#### Elective backlog and recovery

Across all system-region-quarter observations in 2019, mean elective wait was
9.02 weeks; in 2021 it was 16.98 weeks. The comparison by country averages
regions within each country first. France had the largest country-average
increase (+21.58 weeks); New Zealand had the smallest (+1.20 weeks). All 32
countries had an increase in this dataset.

For transparent interpretation of “a similar amount,” changes are reported in
predefined 5-week bands rather than being described as a statistical cluster:

| Country-average wait change, 2019 to 2021 | Countries |
|---|---:|
| Decreased | 0 |
| Increased by less than 5 weeks | 6 |
| Increased by 5 to under 10 weeks | 15 |
| Increased by 10 to under 15 weeks | 10 |
| Increased by 15 weeks or more | 1 |

Quarterly mean waits for the specified countries declined between 2022 Q1 and
2024 Q4: Germany 14.56 to 9.05 weeks; Denmark 11.78 to 8.88; Sweden 11.75 to
8.45; Finland 10.80 to 8.59; and Norway 10.41 to 7.51. These are averages
across each country’s fictional regions.

#### UK and EU members

Country-level annual averages are calculated first, then countries in the EU
cohort are given equal weight. The UK is compared as its own cohort.

| Measure | UK, 2018–2024 mean | EU-member, 2018–2024 mean | UK minus EU |
|---|---:|---:|---:|
| Health spending per person | $4,781.20 | $5,537.09 | −$755.89 |
| Elective wait | 12.52 weeks | 12.77 weeks | −0.25 weeks |
| Workforce vacancies | 12.95% | 7.82% | +5.13 percentage points |

For elective waits, the UK averaged 7.80 weeks versus 8.92 for EU members in
2019. By 2024, the UK averaged 15.49 weeks versus 11.49 for EU members. These
are descriptive comparisons in simulated data, not a ranking of real health
systems.

#### Workforce

The mean burnout index by survey year was 58.06 (2018), 60.07 (2019), 65.53
(2020), 69.18 (2021), 72.26 (2022), 67.60 (2023), and 63.68 (2024). The
regional vacancy/burnout correlation was r = 0.58 across 1,484
system-year observations. Correlation does not establish a causal
relationship.

From 2022 to 2024, mean burnout declined from 74.10 to 69.85 in the UK and
from 71.72 to 62.82 across other high-income countries (country-equal means).
The scenario therefore shows a slower decline for the UK cohort; it does not
explain why.

#### Long-running disease measures

Across the six WHO-region series, the average cardiovascular-prevalence measure
was 6.56% in 2018 and 7.46% in 2024; the average diabetes-prevalence measure
was 9.98% and 10.70%, respectively. Regional series are country-equal
averages. The dataset has only one country in the Eastern Mediterranean Region
(Egypt) and one in the South-East Asia Region (India), so those two regional
lines represent a single country each.

Mean recorded cancer incidence per 100,000 was 664.36 in the high-income
country group and 77.14 in the low-income group in 2018; in 2024 the values
were 688.25 and 68.45, respectively. “Recorded” diagnoses can reflect
differences in screening, detection, and reporting as well as disease
occurrence; these results do not establish the underlying burden or explain
the gap.

### Actionable insights for the scenario

- **Prioritize review, not automatic intervention.** Use high CSI as a screening
  signal to identify fictional regions for closer capacity review. CSI is a
  relative composite score, not a validated clinical threshold.
- **Investigate ED throughput and elective-backlog patterns.** The 2022 Q3 ED
  trough and the 2019–2021 wait increases are prompts for operational
  questions, not evidence of a particular cause.
- **Pair workforce measures.** Review vacancy and burnout together and test
  workforce-retention options locally. The observed correlation does not show
  that one measure causes the other.
- **Do not treat scenario savings as observed procurement impact.** Collect
  stock-level, expiry/waste, purchase, energy-use, and emissions data before
  setting a real budget or sustainability target.
- **Validate recommendations with operational owners.** The dashboard’s
  generic triage actions should be checked against local capacity, safety,
  staffing, and procurement constraints before implementation.

### Supply-chain and sustainability scenario

The five supplied tables have no inventory, procurement, stockout, waste, or
facility-energy measurements. Accordingly, the dashboard’s supply-chain tab
accepts explicit hypothetical inputs; it no longer derives an inventory budget
from health spending.

Its estimates use these formulas:

- Inventory waste avoided = assumed annual inventory budget × assumed waste
  rate × assumed ERP/IoT reduction.
- Stockout spend exposure mitigated = assumed budget × assumed pharma/PPE
  share × assumed stockout rate × assumed mitigation rate. This is a spend
  proxy, not a count of stockouts or patients affected.
- Energy saved = assumed annual energy use × assumed efficiency improvement.
- Carbon avoided = energy saved × assumed grid carbon intensity, converted
  from kilograms to tonnes.

For illustration only, the default inputs ($5,000,000 assumed inventory
budget, 12% waste, 35% reduction, 55% pharma/PPE share, 10% stockout rate,
40% mitigation, 8,000 MWh energy use, 18% energy improvement, and 0.40 kg
CO₂e/kWh) yield $210,000 modeled inventory waste avoided, $110,000 modeled
stockout spend exposure mitigated, 1,440 MWh saved, and 576 tCO₂e avoided.
These outputs are mathematical consequences of the assumptions, not measured
findings.

### Methods and limitations

- **Source and scope:** five CSV tables covering 5,936 quarterly observations
  from 212 fictional system regions across 32 countries, 2018–2024, plus
  annual workforce surveys. The dataset documentation marks performance,
  workforce, and spending values as synthetic.
- **Phase definitions:** use the supplied `pandemic_phase` labels. Phase means
  average all matching system-region-quarter records.
- **Country comparisons:** average system regions within each country before
  comparing countries. For UK/EU measures, average country-year values within
  each cohort, then average the yearly cohort values for the full-period
  comparison. Overall phase and year means are system-region weighted.
- **Workforce:** workforce measures are annual; repeated quarterly joins are
  deduplicated to one row per system and survey year before workforce
  summaries. UK and other high-income comparisons first average regions
  within country, then give countries equal weight.
- **Disease:** average regions within country-year, then average countries
  within WHO region or income group. Cancer results refer to recorded
  incidence, not age-standardized underlying disease burden.
- **CSI:** the engine min-max normalizes ICU occupancy, beds, ED four-hour
  performance, elective waits, vacancies, and burnout across this dataset,
  reversing the direction for beds and ED performance, then takes their mean.
  It is useful for relative exploration within this scenario, not a validated
  clinical score or a stable threshold for real systems.
- **ML estimator:** the Random Forest is trained through 2022 and tested on
  2023–2024. Its holdout MAE is 2.954 weeks versus 3.145 weeks for the
  baseline; R² is 0.031. The improvement is modest, and the model is not
  externally validated for operational use.
- **Causality and generalization:** comparisons are descriptive. No finding
  establishes causation, and no synthetic performance figure should be cited
  as a real-world statistic.

> Source: HealthPulse AI Synthetic Dataset (2018–2024). Simulated figures for
> scenario modeling only; not real-world statistics.
