# Food Waste Forecast – Contract Catering

[![tests](https://github.com/Moltazim-Data/food-waste-forecast/actions/workflows/tests.yml/badge.svg)](https://github.com/Moltazim-Data/food-waste-forecast/actions/workflows/tests.yml) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

> Practice project: forecasting meal portions per site (kindergarten, school, staff restaurant, care home) instead of "last week + 10 % buffer" – with a fair comparison at the same service level and Power BI-ready output.

⚠️ **Synthetic sample data** – no real company data. kg and € values are based on assumptions. The detailed report and Power BI guide are written in **German**.

## Result

| KPI (test period 2026-07-01 – 2026-10-31) | Today (last week × 1.1) | ML forecast | Change |
|---|---|---|---|
| Waste (portions) | 74,740 | 40,760 | **−45.5 %** |
| Waste rate | 11.5 % | 6.6 % | |
| Waste (kg, assumption 0.4 kg/portion) | 29,896 | 16,304 | −13,592 kg |
| Food cost wasted (assumption €2.80/portion) | €209,272 | €114,128 | −€95,144 |
| Shortages (portions too few) | 13,348 | 11,878 | |
| Days with a shortage | 22.7 % | 24.9 % | about the same service level |
| Mean absolute error (portions/day) | 38.9 | 23.2 | |

Details, limits and recommendations (German): [`reports/Ergebnisbericht.md`](reports/Ergebnisbericht.md)

![Waste per week](reports/figures/abfall_pro_woche.png)

## Approach
1. **Data** (`src/generate_data.py`): 30 sites, 2025-01-01 – 2026-10-31; weekday, school holidays, public holidays, menu, temperature, special events.
2. **Current rule (baseline):** order = actual demand on the same weekday last week × 1.10.
3. **ML forecast** (`src/forecast.py`): gradient boosting with calendar, menu, weather and lag features (past data only).
4. **Fair comparison:** safety factor tuned on a validation period (Apr–Jun 2026) so shortage days ≈ today; measured on the test period (Jul–Oct 2026).
5. **Power BI output:** `data/fact_forecast.csv` + DAX measures in `powerbi/PowerBI_Anleitung.md`.

## Quick start
```bash
pip install -r requirements.txt
python src/generate_data.py
python src/forecast.py
pytest -q
```

## Project structure
```
src/            generate_data.py · forecast.py
data/           daily_demand.csv · dim_location.csv · fact_forecast.csv
reports/        Ergebnisbericht.md · results.json · figures/
powerbi/        PowerBI_Anleitung.md (model, DAX, page layout)
tests/          test_pipeline.py
```

## What I learned
- Cutting waste is easy – doing it **without** more shortages is the real task.
- One safety factor is not enough for all site types.
- For real use: pilot, feedback from the kitchens, a human makes the final call.

**Tech:** Python · pandas · scikit-learn · matplotlib · pytest · Power BI (DAX)

## License
MIT – see [LICENSE](LICENSE). Sample data only.

---

### 🇩🇪 Kurzfassung
Praxisprojekt: Portionsprognose für 30 Standorte der Gemeinschaftsverpflegung statt „Vorwoche + 10 %“. Im Testzeitraum sinkt der Abfall um **45,5 %** bei etwa gleichem Serviceniveau. Synthetische Musterdaten; Ergebnisbericht und Power-BI-Anleitung auf Deutsch.

**Author:** Abdelhamid Moltazim · Vienna
