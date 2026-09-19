import pandas as pd
from fastapi.testclient import TestClient

from retail_c360.api import create_app
from retail_c360.core import REQUIRED_COLUMNS, build_features, fetch_dataset
from retail_c360 import streamlit_app


def data():
    return pd.DataFrame([
        ["1", "A", "a", 2, "2024-01-01", 5, 10, "UK"],
        ["2", "A", "a", 1, "2024-02-01", 5, 10, "UK"],
        ["3", "B", "b", 3, "2024-01-10", 4, 20, "UK"],
    ], columns=REQUIRED_COLUMNS)


def test_features_have_business_metrics():
    out = build_features(data())
    assert out.loc[out.CustomerID == 10, "revenue"].iloc[0] == 15
    assert {"retained", "frequency", "customer_value", "rfm_score", "segment"} <= set(out.columns)
    assert {"R_score", "F_score", "M_score"} <= set(out.columns)
    assert (
        out["rfm_score"] == out["R_score"].astype(int) + out["F_score"].astype(int) + out["M_score"].astype(int)
    ).all()


def test_api_routes(tmp_path):
    cache = tmp_path / "cache.csv"
    data().to_csv(cache, index=False)
    client = TestClient(create_app(cache))
    for route in ["/revenue", "/retention", "/frequency", "/value", "/segments"]:
        response = client.get(route)
        assert response.status_code == 200
        assert response.json()


def test_fetch_calls_uci(monkeypatch, tmp_path):
    class Dataset:
        data = type("D", (), {"features": data()})()

    calls = []

    def fake_fetch(**kwargs):
        calls.append(kwargs)
        return Dataset()

    monkeypatch.setattr("ucimlrepo.fetch_ucirepo", fake_fetch)
    target = fetch_dataset(tmp_path / "online_retail.parquet")
    assert calls == [{"id": 352}]
    assert target.exists()


def test_streamlit_module_builds_ui():
    assert callable(streamlit_app.main)
