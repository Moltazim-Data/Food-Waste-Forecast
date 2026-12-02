import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from generate_data import build  # noqa: E402
from forecast import add_features, kpis  # noqa: E402


def test_data_shape_and_no_negative_values():
    fact, dim = build(seed=1)
    assert dim.location_id.nunique() == 30
    assert (fact.portionen_ist >= 0).all()
    # Schulen liefern nicht in den Ferien
    schools = fact.merge(dim, on="location_id").query("typ == 'Schule'")
    assert schools.schulferien.sum() == 0


def test_lag_features_use_only_past():
    fact, dim = build(seed=1)
    df = add_features(fact, dim)
    one = df[df.location_id == "L01"].reset_index(drop=True)
    # lag_1 von Zeile i = Ist von Zeile i-1
    assert one.loc[5, "lag_1"] == one.loc[4, "portionen_ist"]


def test_kpis():
    actual = pd.Series([100, 100, 100])
    order = pd.Series([110, 90, 100])
    k = kpis(actual, order)
    assert k["abfall_portionen"] == 10
    assert k["fehl_portionen"] == 10
    assert round(k["tage_mit_fehlmenge_pct"], 1) == 33.3
