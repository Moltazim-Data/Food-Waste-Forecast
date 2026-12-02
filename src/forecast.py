"""Vergleicht die heutige Bestellregel mit einer ML-Prognose und berechnet Abfall, Fehlmengen und Kosten.

Baseline (heutige Praxis, Annahme): Bestellung = Ist-Menge am selben Wochentag der Vorwoche × 1,10 Puffer.
ML: Gradient Boosting (Median-Prognose) mit Kalender-, Menü-, Wetter- und Verlaufsmerkmalen + Sicherheitsfaktor.
Fairer Vergleich: Der Sicherheitsfaktor wird auf einem Validierungszeitraum (01.04.–30.06.2026) so gewählt,
dass die ML-Bestellung NICHT öfter zu wenig liefert als die heutige Regel (gleiches Serviceniveau).
Training: bis 30.06.2026 · Test: 01.07.–31.10.2026 (vom Modell nie gesehen)

Ausgabe: data/fact_forecast.csv, reports/results.json, reports/figures/*.png
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

ROOT = Path(__file__).resolve().parents[1]
DATA, REP = ROOT / "data", ROOT / "reports"
SPLIT = pd.Timestamp("2026-07-01")
PORTION_KG = 0.40       # Annahme: Gewicht einer Portion
PORTION_COST = 2.80     # Annahme: Wareneinsatz pro Portion in €
BUFFER = 1.10           # heutiger Sicherheitspuffer
VALID_START = pd.Timestamp("2026-04-01")
SAFETY_GRID = np.round(np.arange(1.00, 1.31, 0.01), 2)


def add_features(df: pd.DataFrame, dim: pd.DataFrame) -> pd.DataFrame:
    df = df.merge(dim[["location_id", "typ", "basis_portionen"]], on="location_id")
    df = df.sort_values(["location_id", "datum"]).copy()
    df["wochentag"] = df.datum.dt.weekday
    df["monat"] = df.datum.dt.month
    g = df.groupby("location_id")["portionen_ist"]
    # nur Vergangenheitswerte (shift) → keine Datenleckage
    df["lag_1"] = g.shift(1)
    df["lag_wt"] = df.groupby(["location_id", "wochentag"])["portionen_ist"].shift(1)   # gleicher Wochentag, letzte Woche
    df["mean_4wt"] = df.groupby(["location_id", "wochentag"])["portionen_ist"].transform(lambda s: s.shift(1).rolling(4, 1).mean())
    df["mean_10"] = g.transform(lambda s: s.shift(1).rolling(10, 1).mean())
    for col in ["typ", "menu_typ"]:
        df[col] = df[col].astype("category")
    df["location_cat"] = df["location_id"].astype("category")
    return df


FEATURES = ["typ", "location_cat", "basis_portionen", "wochentag", "monat", "menu_typ", "temperatur_c",
            "schulferien", "feiertag", "lag_1", "lag_wt", "mean_4wt", "mean_10"]


def kpis(actual: pd.Series, order: pd.Series) -> dict:
    waste = (order - actual).clip(lower=0)
    short = (actual - order).clip(lower=0)
    return {
        "bestellt": int(order.sum()), "ist": int(actual.sum()),
        "abfall_portionen": int(waste.sum()), "fehl_portionen": int(short.sum()),
        "abfall_kg": int(round(waste.sum() * PORTION_KG)),
        "abfall_kosten_eur": int(round(waste.sum() * PORTION_COST)),
        "mae": round(float((order - actual).abs().mean()), 1),
        "abfall_quote_pct": round(float(100 * waste.sum() / order.sum()), 1),
        "tage_mit_fehlmenge_pct": round(float(100 * (short > 0).mean()), 1),
    }


def main() -> None:
    raw = pd.read_csv(DATA / "daily_demand.csv", parse_dates=["datum"])
    dim = pd.read_csv(DATA / "dim_location.csv")
    df = add_features(raw, dim).dropna(subset=["lag_wt"])  # erste Woche je Standort ohne Historie

    # Baseline: gleicher Wochentag letzte Woche × Puffer
    df["bestellung_baseline"] = np.ceil(df["lag_wt"] * BUFFER)

    def make_model():
        return HistGradientBoostingRegressor(loss="absolute_error", max_iter=400, learning_rate=0.05,
                                             categorical_features="from_dtype", random_state=0)

    def shortage_days(actual, order):
        return 100 * ((actual - order) > 0).mean()

    # 1) Sicherheitsfaktor auf Validierung bestimmen (Test bleibt unberührt)
    fit_part, valid = df[df.datum < VALID_START], df[(df.datum >= VALID_START) & (df.datum < SPLIT)].copy()
    m_val = make_model().fit(fit_part[FEATURES], fit_part["portionen_ist"])
    pred_val = m_val.predict(valid[FEATURES])
    target = shortage_days(valid.portionen_ist, valid.bestellung_baseline)
    safety = next((k for k in SAFETY_GRID if shortage_days(valid.portionen_ist, np.ceil(pred_val * k)) <= target), SAFETY_GRID[-1])

    # 2) Endmodell auf allen Daten bis 30.06.2026, Anwendung auf Test
    train, test = df[df.datum < SPLIT], df[df.datum >= SPLIT].copy()
    model = make_model().fit(train[FEATURES], train["portionen_ist"])
    test["prognose_ml"] = model.predict(test[FEATURES]).round(1)
    test["bestellung_ml"] = np.ceil(test["prognose_ml"] * safety)

    base = kpis(test.portionen_ist, test.bestellung_baseline)
    ml = kpis(test.portionen_ist, test.bestellung_ml)
    saved = base["abfall_portionen"] - ml["abfall_portionen"]
    res = {
        "zeitraum_test": f"{test.datum.min().date()} – {test.datum.max().date()}",
        "zeilen_test": int(len(test)), "standorte": int(test.location_id.nunique()),
        "annahmen": {"portion_kg": PORTION_KG, "kosten_pro_portion_eur": PORTION_COST, "puffer_baseline": BUFFER, "ml_sicherheitsfaktor": float(safety), "fehltage_ziel_validierung_pct": round(float(target), 1)},
        "baseline": base, "ml": ml,
        "abfall_reduktion_pct": round(100 * saved / base["abfall_portionen"], 1),
        "abfall_gespart_kg": round(saved * PORTION_KG),
        "kosten_gespart_eur": round(saved * PORTION_COST),
        "kosten_gespart_eur_pro_jahr_hochgerechnet": round(saved * PORTION_COST * 365 / test.datum.nunique()),
    }
    by_type = []
    for typ, grp in test.groupby("typ", observed=True):
        b, m = kpis(grp.portionen_ist, grp.bestellung_baseline), kpis(grp.portionen_ist, grp.bestellung_ml)
        by_type.append({"typ": typ, "abfall_baseline": b["abfall_portionen"], "abfall_ml": m["abfall_portionen"],
                        "reduktion_pct": round(100 * (b["abfall_portionen"] - m["abfall_portionen"]) / max(b["abfall_portionen"], 1), 1),
                        "fehltage_baseline_pct": b["tage_mit_fehlmenge_pct"], "fehltage_ml_pct": m["tage_mit_fehlmenge_pct"]})
    res["nach_typ"] = by_type

    REP.mkdir(exist_ok=True); (REP / "figures").mkdir(exist_ok=True)
    (REP / "results.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    # Power-BI-Faktentabelle
    out = test[["datum", "location_id", "typ", "menu_typ", "temperatur_c", "schulferien", "portionen_ist",
                "bestellung_baseline", "prognose_ml", "bestellung_ml"]].copy()
    out["abfall_baseline"] = (out.bestellung_baseline - out.portionen_ist).clip(lower=0)
    out["abfall_ml"] = (out.bestellung_ml - out.portionen_ist).clip(lower=0)
    out["fehl_baseline"] = (out.portionen_ist - out.bestellung_baseline).clip(lower=0)
    out["fehl_ml"] = (out.portionen_ist - out.bestellung_ml).clip(lower=0)
    out.to_csv(DATA / "fact_forecast.csv", index=False)

    # Diagramme
    wk = out.set_index("datum").resample("W")[["abfall_baseline", "abfall_ml"]].sum()
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(wk.index, wk.abfall_baseline, label="Heute (Vorwoche × 1,10)", color="#b3261e", lw=2)
    ax.plot(wk.index, wk.abfall_ml, label="ML-Prognose", color="#1f8a4c", lw=2)
    ax.set_title("Lebensmittelabfall pro Woche (Portionen) – Testzeitraum"); ax.set_ylabel("Portionen")
    ax.grid(alpha=.3); ax.legend(frameon=False); fig.tight_layout(); fig.savefig(REP / "figures/abfall_pro_woche.png", dpi=150)

    bt = pd.DataFrame(by_type)
    fig, ax = plt.subplots(figsize=(8, 4)); x = np.arange(len(bt))
    ax.bar(x - .2, bt.abfall_baseline, .4, label="Heute", color="#b3261e")
    ax.bar(x + .2, bt.abfall_ml, .4, label="ML", color="#1f8a4c")
    ax.set_xticks(x, bt.typ); ax.set_title("Abfall nach Standorttyp (Portionen, Testzeitraum)")
    ax.grid(axis="y", alpha=.3); ax.legend(frameon=False); fig.tight_layout(); fig.savefig(REP / "figures/abfall_nach_typ.png", dpi=150)

    loc = test[test.location_id == test.location_id.iloc[0]].set_index("datum").iloc[:40]
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(loc.index, loc.portionen_ist, "k-", lw=2, label="Ist")
    ax.plot(loc.index, loc.bestellung_baseline, "--", color="#b3261e", label="Bestellung heute")
    ax.plot(loc.index, loc.bestellung_ml, "--", color="#1f8a4c", label="Bestellung ML")
    ax.set_title(f"Beispiel-Standort {loc.location_id.iloc[0]}: Ist vs. Bestellung"); ax.grid(alpha=.3); ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(REP / "figures/beispiel_standort.png", dpi=150)

    print(json.dumps({k: res[k] for k in ["abfall_reduktion_pct", "abfall_gespart_kg", "kosten_gespart_eur"]}, ensure_ascii=False))
    print("sicherheitsfaktor", safety); print("baseline", base); print("ml", ml)


if __name__ == "__main__":
    main()
