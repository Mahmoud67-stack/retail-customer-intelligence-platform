from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sqlalchemy import create_engine

REQUIRED_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
]


def fetch_dataset(path: str | Path) -> Path:
    """Fetch UCI dataset 352 and cache its tabular contents locally."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        return target
    from ucimlrepo import fetch_ucirepo

    data = fetch_ucirepo(id=352)
    frame = data.data.features.copy()
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"Dataset missing columns: {missing}")
    try:
        frame.to_parquet(target, index=False)
    except (ImportError, ModuleNotFoundError):
        frame.to_csv(target, index=False)
    return target


def _read(path: str | Path) -> pd.DataFrame:
    try:
        return pd.read_parquet(path)
    except (ImportError, ModuleNotFoundError, OSError, ValueError):
        return pd.read_csv(path)


def _kmeans(values: pd.DataFrame, clusters: int) -> pd.Series:
    """Return deterministic standardized scikit-learn k-means labels."""
    scaled = StandardScaler().fit_transform(values.to_numpy(dtype=float))
    model = KMeans(n_clusters=clusters, random_state=42, n_init=10)
    return pd.Series(model.fit_predict(scaled), index=values.index, dtype="int64")


def build_features(transactions: pd.DataFrame, db_path: str | Path = ":memory:") -> pd.DataFrame:
    """Use SQLAlchemy-backed SQLite aggregation, RFM scoring, and k-means segments."""
    frame = transactions.copy()[REQUIRED_COLUMNS]
    frame["InvoiceDate"] = pd.to_datetime(frame["InvoiceDate"])
    frame["CustomerID"] = pd.to_numeric(frame["CustomerID"], errors="coerce")
    frame = frame.dropna(subset=["CustomerID", "InvoiceNo", "InvoiceDate"])
    frame["CustomerID"] = frame["CustomerID"].astype(int)
    frame["revenue"] = frame["Quantity"].astype(float) * frame["UnitPrice"].astype(float)
    database = "sqlite:///:memory:" if str(db_path) == ":memory:" else f"sqlite:///{db_path}"
    engine = create_engine(database)
    try:
        frame.to_sql("invoices", engine, if_exists="replace", index=False)
        result = pd.read_sql_query(
            """SELECT CustomerID, SUM(revenue) revenue,
            COUNT(DISTINCT InvoiceNo) frequency, COUNT(DISTINCT date(InvoiceDate)) purchase_days,
            MAX(InvoiceDate) last_purchase, MIN(InvoiceDate) first_purchase
            FROM invoices WHERE Quantity > 0 AND UnitPrice >= 0 GROUP BY CustomerID""",
            engine,
        )
    finally:
        engine.dispose()
    result["last_purchase"] = pd.to_datetime(result["last_purchase"])
    result["first_purchase"] = pd.to_datetime(result["first_purchase"])
    result["recency"] = (result["last_purchase"].max() - result["last_purchase"]).dt.days
    result["customer_value"] = result["revenue"] / result["frequency"]
    result["retained"] = (result["purchase_days"] > 1).astype(int)
    for column, score in [("recency", "R_score"), ("frequency", "F_score"), ("revenue", "M_score")]:
        result[score] = pd.qcut(
            result[column].rank(method="first"), 5, labels=False, duplicates="drop"
        ) + 1
    result["R_score"] = 6 - result["R_score"]
    result["rfm_score"] = result[["R_score", "F_score", "M_score"]].sum(axis=1)
    features = result[["recency", "frequency", "revenue"]].fillna(0)
    clusters = min(3, len(result))
    result["segment"] = _kmeans(features, clusters) if clusters > 1 else 0
    result["segment"] = result["segment"].astype(int)
    return result


def persist_features_mongo(
    features: pd.DataFrame,
    uri: str = "mongodb://localhost:27017",
    database: str = "retail_c360",
    collection: str = "customer_features",
) -> int:
    """Replace the Mongo-compatible customer feature collection when Mongo is available."""
    from pymongo import MongoClient

    documents = features.to_dict(orient="records")
    client: Any
    with MongoClient(uri, serverSelectionTimeoutMS=1000) as client:
        target = client[database][collection]
        target.delete_many({})
        if documents:
            target.insert_many(documents)
    return len(documents)


def build_from_cache(path: str | Path, db_path: str | Path = ":memory:") -> pd.DataFrame:
    return build_features(_read(path), db_path)
