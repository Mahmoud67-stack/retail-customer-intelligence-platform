# Retail Customer Intelligence Platform

A local Customer 360 workspace for invoice-level retail analytics. The project addresses the need to compute revenue, purchase frequency, customer value, retention indicators, RFM scores, and behavioral segments from a reproducible transaction dataset without presenting model output as commercial performance.

## Architecture

The CLI fetches the UCI Online Retail feature table through `fetch_ucirepo(id=352)`, validates the required invoice schema, and writes a local cache. The feature pipeline reads the cache, performs customer-level aggregation with SQLAlchemy and SQLite, derives recency, customer value, and a repeat-purchase retention indicator with pandas, scores RFM dimensions, and applies standardized scikit-learn k-means clustering with a fixed random state. [evidence: retail_c360/core.py]

FastAPI exposes read-only customer metric routes and a customer records route. The Streamlit page is defined in Python and reads the same local cache. Mongo-compatible persistence is available through an explicit library function; it is not part of the CLI workflow. [evidence: retail_c360/api.py] [evidence: retail_c360/streamlit_app.py] [evidence: retail_c360/core.py]

## Setup

The project targets Python 3.12. Install runtime dependencies with the pinned requirements file:

```bash
python -m pip install -r requirements.txt
```

Install development and test tools when needed:

```bash
python -m pip install -r requirements-dev.txt
```

## Local execution

Fetch the dataset and write the customer feature report:

```bash
retail-c360 --cache data/online_retail.parquet --report data/customer_features.csv
```

Start the API on localhost:

```bash
uvicorn retail_c360.api:app --host 127.0.0.1 --port 8000
```

Start the code-built Streamlit interface on localhost:

```bash
streamlit run retail_c360/streamlit_app.py --server.address 127.0.0.1
```

The first CLI run calls the UCI fetch client. If the cache already exists, the fetch function reuses it. The cache reader can read the locally written tabular data even when parquet support is unavailable and the fetch path has fallen back to CSV content. [evidence: retail_c360/core.py] [evidence: retail_c360/cli.py]

## Data provenance

The source is the UCI Online Retail dataset: https://archive.ics.uci.edu/dataset/352/online+retail. The implementation fetches it automatically with `fetch_ucirepo(id=352)` and requires no login, API key, upload, or manual labeling. The expected invoice fields are `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, and `Country`. [evidence: retail_c360/core.py]

Use the dataset locally according to the UCI repository terms published on the dataset page. Do not treat the cached source data as a proprietary redistributed dataset. The project makes no claim that the source contains personally identifying information beyond the supplied dataset metadata and makes no production or commercial outcome claim.

## Verified results

The implementation and quality gates provide evidence that:

- The fetch test verifies that the UCI client is called with dataset identifier 352 and that a local target is produced. [evidence: tests/test_core.py]
- The feature test verifies a revenue calculation on synthetic invoices, the presence of retention, frequency, customer value, RFM, and segment fields, and that the RFM total combines its component scores. [evidence: tests/test_core.py]
- The API test exercises the revenue, retention, frequency, value, and segment routes through FastAPI `TestClient` using a local CSV fixture. [evidence: tests/test_core.py]
- The Streamlit test verifies that the page module imports and exposes a callable `main` function. [evidence: tests/test_core.py]
- The supplied objective gates passed for pytest, Ruff, Mypy, compilation, dependency validation, required documentation, placeholder scanning, and secret scanning. [evidence: tests/test_core.py]

These checks establish implementation behavior on the supplied synthetic fixture and API paths; they are not a validation of business value, predictive quality, or production readiness.

## Limitations

- `retained` is a binary repeat-purchase indicator based on purchases occurring on more than one distinct date. It is not cohort retention or period-based retention.
- Tests do not assert exact values for every metric and customer, do not cover every RFM component independently, and do not establish segment coverage for every customer. [evidence: tests/test_core.py]
- The Streamlit test checks importability and callability but does not execute the page with mocked Streamlit calls.
- Mongo persistence has no mocked integration test for replacement behavior, connection handling, or BSON compatibility.
- The feature builder does not explicitly handle a transaction set that becomes empty after cleaning or SQL filtering.
- The API builds the complete feature table synchronously during application creation, including for the module-level default app.
- Automatic caching may write CSV content to a path ending in `.parquet` when parquet support is unavailable; the reader compensates for this, but the extension can be misleading.
- Mongo persistence is a library capability only and is not exposed by the documented CLI.
- The API and Streamlit commands are documented for localhost use and make no production authentication or deployment claim.

## Future work

Future engineering work should first strengthen metric-semantic tests, including exact retention, frequency, value, recency, RFM component, and segment assertions across representative customers. Additional work should execute the Streamlit page in a mocked UI test, add mocked Mongo persistence coverage, define explicit empty-input behavior, and improve cache format signaling. Cohort- or period-based retention and a less eager API materialization strategy would also address documented analytical and operational limitations. These are proposed improvements, not current capabilities.