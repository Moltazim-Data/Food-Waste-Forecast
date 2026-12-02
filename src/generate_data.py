"""Erzeugt synthetische Tagesdaten für eine Gemeinschaftsverpflegung (Musterdaten, keine echten Firmendaten).

30 Standorte (Kindergärten, Schulen, Betriebsrestaurants, Pflegeheime), 01.01.2025–31.10.2026.
Ausgabe: data/daily_demand.csv, data/dim_location.csv
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
OUT = Path(__file__).resolve().parents[1] / "data"

# Vereinfachter Ferien-/Feiertagskalender (Annäherung an Wien, nur für Musterdaten)
SCHOOL_HOLIDAYS = [
    ("2025-02-03", "2025-02-08"), ("2025-04-12", "2025-04-22"), ("2025-06-28", "2025-08-31"),
    ("2025-10-27", "2025-10-31"), ("2025-12-24", "2026-01-06"), ("2026-02-02", "2026-02-07"),
    ("2026-03-28", "2026-04-07"), ("2026-07-04", "2026-09-06"), ("2026-10-26", "2026-10-31"),
]
PUBLIC_HOLIDAYS = pd.to_datetime([
    "2025-01-01", "2025-01-06", "2025-04-21", "2025-05-01", "2025-05-29", "2025-06-09", "2025-06-19",
    "2025-08-15", "2025-10-26", "2025-11-01", "2025-12-08", "2025-12-25", "2025-12-26",
    "2026-01-01", "2026-01-06", "2026-04-06", "2026-05-01", "2026-05-14", "2026-05-25", "2026-06-04",
    "2026-08-15", "2026-10-26",
])
MENU_FACTOR = {"Fleisch": 1.00, "Vegetarisch": 0.93, "Fisch": 0.88, "Süßspeise": 1.05, "Eintopf": 0.95}
TYPES = {  # typ: (anzahl, basis_portionen (min,max), offen_am_wochenende)
    "Kindergarten": (8, (40, 110), False),
    "Schule": (10, (120, 420), False),
    "Betriebsrestaurant": (8, (150, 600), False),
    "Pflegeheim": (4, (80, 200), True),
}
WEEKDAY_FACTOR = {
    "Kindergarten": [1.00, 1.00, 0.98, 0.97, 0.90, 0, 0],
    "Schule": [1.00, 1.02, 0.97, 1.00, 0.85, 0, 0],
    "Betriebsrestaurant": [1.00, 1.05, 1.03, 0.98, 0.78, 0, 0],
    "Pflegeheim": [1.00, 1.00, 1.00, 1.00, 1.00, 0.97, 0.97],
}


def in_school_holidays(d: pd.Timestamp) -> bool:
    return any(pd.Timestamp(a) <= d <= pd.Timestamp(b) for a, b in SCHOOL_HOLIDAYS)


def build(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    locs = []
    i = 1
    for typ, (n, (lo, hi), _) in TYPES.items():
        for _ in range(n):
            locs.append({"location_id": f"L{i:02d}", "typ": typ, "bezirk": int(rng.integers(1, 24)),
                         "basis_portionen": int(rng.integers(lo, hi))})
            i += 1
    dim_loc = pd.DataFrame(locs)

    dates = pd.date_range("2025-01-01", "2026-10-31", freq="D")
    # Temperatur (Wien, saisonal) – ein Wert pro Tag für alle Standorte
    doy = dates.dayofyear.values
    temp = 11 + 11 * np.sin(2 * np.pi * (doy - 110) / 365) + rng.normal(0, 3, len(dates))
    menu = rng.choice(list(MENU_FACTOR), size=len(dates), p=[0.32, 0.28, 0.12, 0.12, 0.16])
    day = pd.DataFrame({"datum": dates, "temperatur_c": temp.round(1), "menu_typ": menu})

    rows = []
    for _, loc in dim_loc.iterrows():
        open_we = TYPES[loc.typ][2]
        trend = rng.normal(0.0004, 0.0002)  # leichtes Wachstum pro Tag
        for k, d in enumerate(day.itertuples(index=False)):
            ts = pd.Timestamp(d.datum)
            wd = ts.weekday()
            if wd >= 5 and not open_we:
                continue
            ferien = in_school_holidays(ts)
            feiertag = ts in PUBLIC_HOLIDAYS
            if loc.typ == "Schule" and (ferien or feiertag):
                continue  # geschlossen, keine Lieferung
            if loc.typ in ("Kindergarten", "Betriebsrestaurant") and feiertag:
                continue
            f = WEEKDAY_FACTOR[loc.typ][wd] * MENU_FACTOR[d.menu_typ]
            if ferien and loc.typ == "Kindergarten":
                f *= 0.62
            if ferien and loc.typ == "Betriebsrestaurant":
                f *= 0.80
            if d.temperatur_c > 28 and loc.typ != "Pflegeheim":
                f *= 0.90  # Hitze: weniger warme Mahlzeiten
            if ts.weekday() == 4 and loc.typ == "Betriebsrestaurant" and ts.month in (7, 8):
                f *= 0.85  # Sommer-Freitage
            event = rng.random() < 0.015  # Ausflug, Veranstaltung, Krankheitswelle
            if event:
                f *= rng.choice([0.55, 1.25])
            demand = loc.basis_portionen * f * (1 + trend * k) * rng.normal(1, 0.06)
            rows.append({"datum": ts, "location_id": loc.location_id, "menu_typ": d.menu_typ,
                         "temperatur_c": d.temperatur_c, "schulferien": int(ferien), "feiertag": int(feiertag),
                         "sonderereignis": int(event), "portionen_ist": max(int(round(demand)), 0)})
    fact = pd.DataFrame(rows).sort_values(["location_id", "datum"]).reset_index(drop=True)
    return fact, dim_loc


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fact, dim_loc = build()
    fact.to_csv(OUT / "daily_demand.csv", index=False)
    dim_loc.to_csv(OUT / "dim_location.csv", index=False)
    print(f"{len(fact):,} Zeilen, {fact.location_id.nunique()} Standorte, "
          f"{fact.datum.min().date()} – {fact.datum.max().date()}")
