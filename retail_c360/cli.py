from __future__ import annotations

import argparse
from pathlib import Path

from .core import build_from_cache, fetch_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch UCI Online Retail and build Customer 360 features")
    parser.add_argument("--cache", default="data/online_retail.parquet")
    parser.add_argument("--report", default="data/customer_features.csv")
    args = parser.parse_args()
    cache = fetch_dataset(args.cache)
    report = Path(args.report)
    report.parent.mkdir(parents=True, exist_ok=True)
    build_from_cache(cache).to_csv(report, index=False)
    print(report)

if __name__ == "__main__":
    main()
