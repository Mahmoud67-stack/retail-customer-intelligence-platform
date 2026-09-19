from __future__ import annotations

from pathlib import Path
from fastapi import FastAPI, HTTPException

from .core import build_from_cache


def create_app(cache: str | Path = "data/online_retail.parquet") -> FastAPI:
    app = FastAPI(title="Retail Customer 360", version="0.1.0")
    try:
        features = build_from_cache(cache)
    except (FileNotFoundError, OSError, ValueError):
        features = None

    def rows(column: str | None = None):
        if features is None:
            raise HTTPException(503, "Build the local dataset cache first")
        if column is None:
            return features.to_dict(orient="records")
        return features[["CustomerID", column]].to_dict(orient="records")

    @app.get("/health")
    def health() -> dict[str, str]: return {"status": "ok"}
    @app.get("/revenue")
    def revenue(): return rows("revenue")
    @app.get("/retention")
    def retention(): return rows("retained")
    @app.get("/frequency")
    def frequency(): return rows("frequency")
    @app.get("/value")
    def value(): return rows("customer_value")
    @app.get("/segments")
    def segments(): return rows("segment")
    @app.get("/customers")
    def customers(): return rows()
    return app

app = create_app()
