# Cabin Pressure: What Really Drives Airline Passenger Satisfaction

**Fewer than half of the airline's adult passengers are satisfied. Which passengers are unhappiest, what drives satisfaction, and what should the airline fix first?**

Market research analysis of **129,880 real survey responses** (public dataset): data quality control, banner tables with 95% significance letters, top-2-box scoring, key driver analysis and an importance–performance matrix. Python for the analysis, PostgreSQL to cross-check every table.

![Importance-performance matrix](outputs/charts/02_importance_performance.png)

> **How this was built:** with AI assistance. AI tools (such as Claude, ChatGPT or Gemini) helped with the code, formulas, data and documentation. Author: Salil Gokhale.

## Key findings (adult passengers, n = 120,001)

| # | Finding |
| --- | --- |
| 1 | **45.6%** of adult passengers are satisfied (43.4% if under-18s are included). |
| 2 | Business class **70.2%** satisfied vs Economy Plus 26.2% and Economy 19.7%; all three differ significantly at 95%. |
| 3 | **Travel type matters more than class:** personal travellers are unhappy in every class (Business 11.6%, Economy 10.1%, Economy Plus 8.9%), while business travellers reach 72.5% in Business class. |
| 4 | First-time flyers are about half as satisfied as returning ones (**24.0% vs 50.6%**). |
| 5 | **Wifi is the weakest service** (31.7% top-2-box), followed by online booking (34.3%) and gate location (37.0%). |
| 6 | **Online boarding (28.5%) and Wifi (20.2%) make up about half of the drivers** of satisfaction (logistic regression, test AUC 0.907). |
| 7 | Importance–performance: **Wifi and cleanliness are "fix first"** (important but below-median scores); online boarding, leg room, on-board service, entertainment and seat comfort are "protect". |
| 8 | Business travellers in Business class rate online boarding 34.2 points higher than personal travellers in Economy, but rate **departure/arrival time convenience 29.2 points lower**. |
| 9 | Satisfaction drops with arrival delay (49.4% on time, 43.5% at 1–15 min, 38.3% at 16–60 min) and then levels off (38.0% at 60+ min). |
| 10 | Men and women differ by only 1.2 points (46.2% vs 45.0%). It is statistically significant only because the sample is huge, so it is **not** treated as a priority. |

### Recommendations

1. **Fix Wifi first:** the second-biggest driver with the lowest score.
2. **Protect online boarding:** the biggest driver; a drop here would hurt most.
3. **Focus on personal and first-time travellers:** the largest satisfaction gaps are by traveller type, not by cabin class alone.
4. **Review schedule convenience for business travellers:** it is the one service they rate clearly worse.

| Top-2-box by service | Travel type × class |
| --- | --- |
| ![Top-2-box](outputs/charts/01_top2box.png) | ![Travel type by class](outputs/charts/03_travel_type_by_class.png) |

| Key drivers | Arrival delay |
| --- | --- |
| ![Drivers](outputs/charts/04_key_drivers.png) | ![Delays](outputs/charts/05_delays.png) |

## Data

Public **"Airline Passenger Satisfaction"** survey dataset (Kaggle): 129,880 responses, 24 columns, unnamed airline; the survey method is not documented. Raw data is not committed; download it from Kaggle as `airline_passenger_satisfaction.csv`.

| Group | Columns |
| --- | --- |
| Profile | Gender, Age, Customer Type (First-time / Returning), Type of Travel (Business / Personal), Class |
| Trip | Flight Distance, Departure Delay, Arrival Delay (minutes) |
| 14 service ratings | 1–5, where **0 = not applicable** |
| Outcome | Satisfaction: Satisfied / Neutral or Dissatisfied |

## Approach

1. **Quality control (Python):** checked duplicate IDs (0), ratings outside 0–5 (0), under-18 respondents (9,847) and straight-liners giving the same rating to every applicable service (33). Removed 9,879 (7.6%) → **clean base 120,001 adult passengers**. 20,134 "0 = not applicable" ratings were treated as missing, not as low scores, so services like Wifi are not unfairly marked down. 393 missing arrival delays were kept and excluded only from the delay analysis.
2. **Headline and top-2-box:** share rating each service 4 or 5, with "not applicable" excluded from each base.
3. **Banner tables with significance:** % satisfied by class, travel type, customer type and gender; chi-square per banner and pairwise two-proportion z-tests shown as column letters at 95%.
4. **Key driver analysis:** logistic regression on the 14 standardised ratings (70/30 train/test split, test AUC 0.907); relative importance = share of the positive coefficients.
5. **Importance–performance matrix:** importance = correlation with being satisfied, performance = top-2-box, split at the medians.
6. **Segment gap and delays:** top-2-box gaps between the happiest and unhappiest segments; satisfaction by arrival-delay band.
7. **SQL cross-check (PostgreSQL):** the overall score, class banner, top-2-box, travel type × class and delay tables were rebuilt in SQL and match Python exactly.

## Limitations

- **Public dataset:** the airline and the survey method are not documented, so results describe this dataset.
- **Under-18 exclusion is a choice:** under-18 respondents were much less satisfied (16.7%), so excluding them raises the headline from 43.4% to 45.6%. The analysis base is stated as adult passengers.
- **Binary outcome:** satisfaction is only "satisfied" vs "neutral or dissatisfied", so there is no NPS or 5-point overall score.
- **Huge sample:** even tiny gaps are "significant"; findings focus on gaps large enough to matter.
- **Drivers show association, not cause.** Three ratings (time convenience, food and drink, gate location) get negative coefficients once the other ratings are in the model because the ratings overlap; no recommendation is based on a negative coefficient alone. For the same reason the matrix uses simple correlation as importance, which is why cleanliness is "fix first" there despite a small regression share.

## How to run

```bash
pip install -r requirements.txt
# put airline_passenger_satisfaction.csv in this folder
python cabin_pressure.py     # QC + analysis -> outputs/ and results.txt
python charts.py             # report charts -> outputs/charts/

createdb cabin
psql -d cabin -f sql/01_schema.sql      # loads outputs/clean_responses.csv
psql -d cabin -f sql/02_tabulation.sql  # tables to compare with results.txt
```

## Repository structure

| Path | Contents |
| --- | --- |
| `cabin_pressure.py` | QC, top-2-box, banner tables with significance, key drivers, segment gap, delays, Excel workbook |
| `charts.py` | Report charts |
| `sql/` | Table definition and 5 tabulation queries |
| `results.txt` | Every headline number, as printed by the script |
| `outputs/` | QC log, top-2-box, key drivers, segment gap, delay bands, Excel workbook, charts |

## Next steps

Formatted Excel banner tables, a Power BI dashboard and a findings deck.

---
Author: **Salil Gokhale** · MBA, Data Science & Business Analytics · [LinkedIn](https://www.linkedin.com/in/salil-gokhale-analytics)
