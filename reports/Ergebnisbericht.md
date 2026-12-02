# Ergebnisbericht – Portionsprognose gegen Lebensmittelabfall
*Praxisprojekt mit **synthetischen Daten** (30 Standorte, 2.264 Standort-Tage im Test). Alle Euro- und kg-Werte beruhen auf Annahmen.*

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

**Sicherheitsfaktor ML:** 1,09 – auf dem Validierungszeitraum (April–Juni 2026) so gewählt, dass die ML-Bestellung nicht öfter zu wenig liefert als die heutige Regel (22,4 % Fehltage). Der Testzeitraum wurde dafür nicht verwendet.

## Nach Standorttyp
| Typ | Abfall heute | Abfall ML | Reduktion | Fehltage heute | Fehltage ML |
|---|---|---|---|---|---|
| Betriebsrestaurant | 44.161 | 21.198 | −52.0 % | 24.1 % | 35.2 % |
| Kindergarten | 8.563 | 4.134 | −51.7 % | 21.4 % | 25.1 % |
| Pflegeheim | 8.358 | 5.348 | −36.0 % | 21.7 % | 18.1 % |
| Schule | 13.658 | 10.080 | −26.2 % | 23.7 % | 14.2 % |

## Bewertung (gut / nicht gut / tun)
| ✅ Gut | ⚠️ Nicht gut | ➡️ Tun |
|---|---|---|
| Abfall sinkt deutlich bei ähnlichem Serviceniveau | **Betriebsrestaurants** haben mit ML öfter Fehlmengen (Sommer-Freitage, Urlaubszeit) | Sicherheitsfaktor **je Standorttyp** statt global wählen |
| Schulen und Pflegeheime: weniger Abfall **und** weniger Fehltage | synthetische Daten – echte Effekte können kleiner sein | Pilot mit 3–5 echten Standorten, 6 Wochen |
| Modell nutzt nur Vergangenheitswerte (keine Datenleckage) | Sonderereignisse (Ausflüge, Krankheitswellen) sind nicht vorhersehbar | Standorte melden Ausflüge/Events vorab → Merkmal im Modell |

## Hochrechnung (nur Musterdaten)
Auf ein Jahr hochgerechnet entspräche die Einsparung im Musterdatensatz rund **282.338 €** Wareneinsatz für 30 Standorte. Für echte Zahlen braucht es einen Pilot mit echten Bestell- und Ausgabedaten.

## Diagramme
![Abfall pro Woche](figures/abfall_pro_woche.png)
![Abfall nach Typ](figures/abfall_nach_typ.png)
![Beispiel-Standort](figures/beispiel_standort.png)
