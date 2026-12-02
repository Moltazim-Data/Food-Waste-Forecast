# Portionsprognose gegen Lebensmittelabfall – Gemeinschaftsverpflegung

> Praxisprojekt: Eine Prognose für Portionen je Standort (Kindergarten, Schule, Betriebsrestaurant, Pflegeheim) statt „Vorwoche + 10 % Puffer“ – mit fairem Vergleich bei gleichem Serviceniveau und einem Power-BI-Dashboard „Abfall gespart“.
> *Practice project: forecasting meal portions per site to cut food waste in contract catering – fair comparison at equal service level, Power BI-ready output.*

⚠️ **Synthetische Musterdaten** – keine echten Firmendaten. kg- und €-Werte beruhen auf Annahmen.

## Ergebnis

| Kennzahl (Testzeitraum 2026-07-01 – 2026-10-31) | Heute (Vorwoche × 1,1) | ML-Prognose | Veränderung |
|---|---|---|---|
| Abfall (Portionen) | 74.740 | 40.760 | **−45,5 %** |
| Abfallquote | 11,5 % | 6,6 % | |
| Abfall (kg, Annahme 0,4 kg/Portion) | 29.896 | 16.304 | −13.592 kg |
| Wareneinsatz im Abfall (Annahme 2,8 €/Portion) | 209.272 € | 114.128 € | −95.144 € |
| Fehlmengen (Portionen zu wenig) | 13.348 | 11.878 | |
| Tage mit Fehlmenge | 22,7 % | 24,9 % | ungefähr gleiches Serviceniveau |
| Mittlere Abweichung (Portionen/Tag) | 38,9 | 23,2 | |

Details, Grenzen und Empfehlungen: [`reports/Ergebnisbericht.md`](reports/Ergebnisbericht.md)

![Abfall pro Woche](reports/figures/abfall_pro_woche.png)

## Vorgehen
1. **Daten** (`src/generate_data.py`): 30 Standorte, 01.01.2025–31.10.2026, Wochentag, Schulferien, Feiertage, Menü, Temperatur, Sonderereignisse.
2. **Heutige Regel (Baseline):** Bestellung = Ist am gleichen Wochentag der Vorwoche × 1,10.
3. **ML-Prognose** (`src/forecast.py`): Gradient Boosting mit Kalender-, Menü-, Wetter- und Verlaufsmerkmalen (nur Vergangenheit).
4. **Fairer Vergleich:** Sicherheitsfaktor auf Validierung (Apr–Jun 2026) so gewählt, dass Fehlmengen-Tage ≈ heute; Messung auf Test (Jul–Okt 2026).
5. **Output für Power BI:** `data/fact_forecast.csv` + DAX-Measures in `powerbi/PowerBI_Anleitung.md`.

## Schnellstart
```bash
pip install -r requirements.txt
python src/generate_data.py
python src/forecast.py
pytest -q
```

## Projektstruktur
```
src/            generate_data.py · forecast.py
data/           daily_demand.csv · dim_location.csv · fact_forecast.csv
reports/        Ergebnisbericht.md · results.json · figures/
powerbi/        PowerBI_Anleitung.md (Modell, DAX, Seitenaufbau)
tests/          test_pipeline.py
```

## Was ich gelernt habe
- Abfall senken ist leicht – **ohne** mehr Fehlmengen ist die eigentliche Aufgabe.
- Ein einziger Sicherheitsfaktor reicht nicht für alle Standorttypen.
- Für den echten Einsatz: Pilot, Feedback der Küchen, Mensch entscheidet.

**Tech:** Python · pandas · scikit-learn · matplotlib · pytest · Power BI (DAX)
**Autor:** Abdelhamid Moltazim · Wien
