# Power-BI-Dashboard „Abfall gespart“ – Anleitung

## 1. Daten laden
- `data/fact_forecast.csv` (Faktentabelle Testzeitraum)
- `data/dim_location.csv` (Standorte)
- Beziehung: `dim_location[location_id]` 1 → * `fact_forecast[location_id]`
- Datumstabelle: `Datum = CALENDAR(MIN(fact_forecast[datum]), MAX(fact_forecast[datum]))`, als Datumstabelle markieren

## 2. Measures (DAX)
```DAX
Ist Portionen          = SUM ( fact_forecast[portionen_ist] )
Bestellt heute         = SUM ( fact_forecast[bestellung_baseline] )
Bestellt ML            = SUM ( fact_forecast[bestellung_ml] )
Abfall heute           = SUM ( fact_forecast[abfall_baseline] )
Abfall ML              = SUM ( fact_forecast[abfall_ml] )
Abfall gespart         = [Abfall heute] - [Abfall ML]
Abfall gespart %       = DIVIDE ( [Abfall gespart], [Abfall heute] )
Abfallquote ML         = DIVIDE ( [Abfall ML], [Bestellt ML] )
Abfall gespart kg      = [Abfall gespart] * 0.40
Wareneinsatz gespart € = [Abfall gespart] * 2.80
Fehltage heute %       = DIVIDE ( COUNTROWS ( FILTER ( fact_forecast, fact_forecast[fehl_baseline] > 0 ) ), COUNTROWS ( fact_forecast ) )
Fehltage ML %          = DIVIDE ( COUNTROWS ( FILTER ( fact_forecast, fact_forecast[fehl_ml] > 0 ) ), COUNTROWS ( fact_forecast ) )
```

## 3. Seitenaufbau
| Bereich | Visual |
|---|---|
| Oben | 4 KPI-Karten: Abfall gespart %, Abfall gespart kg, Wareneinsatz gespart €, Fehltage ML % vs. heute |
| Links | Liniendiagramm Abfall pro Woche (heute vs. ML) |
| Rechts | Balken Abfall nach Standorttyp |
| Unten | Tabelle Standorte: Abfall heute, Abfall ML, Fehltage – bedingte Formatierung |
| Filter | Standorttyp, Menü-Typ, Monat, Schulferien |

## 4. Storytelling (1 Satz pro Seite)
„Mit der Prognose bestellen wir näher am echten Bedarf: weniger Abfall bei gleichem Service – außer in Betriebsrestaurants, dort passen wir den Sicherheitsfaktor an.“
