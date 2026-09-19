# Architecture

## Components

- `retail_c360/core.py` validates the required invoice fields, fetches and caches the UCI feature table, reads the cache, performs SQLAlchemy-backed SQLite aggregation, derives customer metrics, scores RFM dimensions, clusters customers, and exposes an optional Mongo-compatible persistence function. [evidence: retail_c360/core.py]
- `retail_c360/cli.py` coordinates cache acquisition and CSV report generation. [evidence: retail_c360/cli.py]
- `retail_c360/api.py` creates a read-only FastAPI application with health, metric, segment, and customer routes. [evidence: retail_c360/api.py]
- `retail_c360/streamlit_app.py` defines the exploration page in Python and displays the locally built feature table. [evidence: retail_c360/streamlit_app.py]
- `tests/test_core.py` supplies a small synthetic invoice fixture and checks feature fields, an exact revenue example, API responses, UCI fetch invocation, and Streamlit module callability. [evidence: tests/test_core.py]

## Data flow

The source flow is:

1. The CLI calls `fetch_ucirepo(id=352)` unless the requested cache already exists.
2. The fetch function validates the required invoice columns and writes parquet where supported, otherwise CSV content at the requested path.
3. The cache reader attempts parquet and falls back to CSV.
4. `build_features` converts dates and customer identifiers, removes rows missing required customer, invoice, or date values, calculates line revenue, and loads the frame into SQLite through SQLAlchemy.
5. SQL groups qualifying positive-quantity, non-negative-price transactions by customer to calculate revenue, invoice frequency, distinct purchase days, and first and last purchase dates.
6. Pandas derives recency, customer value, and `retained`, where retention means more than one distinct purchase date.
7. Ranked quintile scores are calculated for recency, frequency, and revenue; the recency score is reversed and the three components are summed into `rfm_score`.
8. Recency, frequency, and revenue are standardized and passed to scikit-learn `KMeans`; the segment count is bounded by the available customer rows and the model uses a fixed random state. [evidence: retail_c360/core.py]

## Control flow

The CLI fetches or reuses the cache, builds features, creates the report directory, and writes customer features as CSV. [evidence: retail_c360/cli.py]

The API creates its application and attempts to build features immediately from the configured cache. If the cache cannot be read or processed, metric requests return an unavailable response until the local cache is built. Successful routes return customer-level records for revenue, retention, frequency, value, segments, or all available customer fields. [evidence: retail_c360/api.py]

The Streamlit entry point configures the page, accepts a local cache path, builds features, and displays a customer count and table. Missing or invalid local data is reported in the page rather than fetched by the UI itself. [evidence: retail_c360/streamlit_app.py]

## Engineering decisions

- SQLite is the reproducible aggregation store used by the implementation and tests, avoiding a required external database daemon.
- SQL performs the core invoice-to-customer aggregation, while pandas handles derived metrics and RFM scoring.
- Standardization precedes k-means so the three clustering inputs contribute on comparable scales; the fixed random state makes the clustering procedure deterministic for the same input. [evidence: retail_c360/core.py]
- The API is read-only and uses the local feature build rather than requiring a running MongoDB service.
- Mongo-compatible persistence is opt-in through `persist_features_mongo`; it replaces the selected collection when a Mongo-compatible server is explicitly available. It is deliberately separate from the reproducible SQLite test path. [evidence: retail_c360/core.py]
- Localhost bind addresses are used in the documented launch commands. No production authentication or deployment guarantee is made. [evidence: README.md]

## Alternatives and trade-offs

A document-store-first design could have made MongoDB the primary persistence layer, but the chosen SQLite path keeps tests self-contained and avoids an unmanaged daemon. The trade-off is that Mongo persistence is an optional library path rather than a fully tested or CLI-integrated workflow.

A cohort or period retention model would provide stronger retention analysis, but the current implementation uses a simpler repeat-purchase indicator. This keeps the feature calculation compact while limiting the meaning of the retention field.

The API eagerly materializes the complete feature table during application creation. This keeps route handlers simple and serves the same computed frame across requests within an app instance, but it can add startup work and repeat processing across workers.

The cache fallback allows execution without parquet support, but may leave CSV content under a `.parquet` filename. The reader handles this fallback; the filename-format mismatch remains a clarity limitation. [evidence: retail_c360/core.py]

## Verification boundaries

The objective gates passed for the supplied pytest suite, Ruff, Mypy, compilation, dependency validation, required documentation, placeholder scanning, and secret scanning. The tests do not fully protect exact metric semantics for every customer, execute the Streamlit UI with mocked calls, or verify Mongo persistence integration. [evidence: tests/test_core.py] [evidence: retail_c360/core.py] [evidence: retail_c360/streamlit_app.py]