# CV notes

## Positioning

This repository is evidence for a compact, local Customer 360 pipeline aimed at data engineering, analytics engineering, and machine learning engineering discussions. It demonstrates how invoice-level data can move from acquisition through SQL aggregation, customer feature construction, segmentation, APIs, and a code-defined UI without claiming commercial impact or model quality. [evidence: retail_c360/core.py] [evidence: retail_c360/api.py] [evidence: retail_c360/streamlit_app.py]

## Truthful role evidence

### Data engineer

- Implemented automatic UCI Online Retail acquisition with schema validation and a local cache. [evidence: retail_c360/core.py]
- Used SQLAlchemy with SQLite for customer-level invoice aggregation and provided a CLI that builds a local report. [evidence: retail_c360/core.py] [evidence: retail_c360/cli.py]
- Kept the primary test path local and independent of a MongoDB daemon; Mongo-compatible persistence is available as an explicit library function. [evidence: retail_c360/core.py] [evidence: tests/test_core.py]

### Analytics engineer

- Built revenue, invoice frequency, purchase-day counts, recency, customer value, a repeat-purchase retention indicator, and RFM component and total fields. [evidence: retail_c360/core.py]
- Exposed customer-level results through read-only FastAPI routes for revenue, retention, frequency, value, and segments. [evidence: retail_c360/api.py]

### Machine learning engineer

- Applied standardized scikit-learn k-means clustering to customer recency, frequency, and revenue features with a fixed random state. [evidence: retail_c360/core.py]
- Included a code-built Streamlit surface for inspecting the generated customer feature table. [evidence: retail_c360/streamlit_app.py]

## Verified engineering evidence

The supplied objective gates passed for the pytest suite, Ruff, Mypy, compilation, dependency validation, documentation presence, placeholder scanning, and secret scanning. The tests cover a synthetic feature build, API route responses, the UCI fetch call, and Streamlit module callability. [evidence: tests/test_core.py]

These checks do not support claims about production scale, predictive performance, commercial lift, or business outcomes.

## Interview talking points

- Explain why SQLite was selected for the reproducible aggregation and test path, while Mongo-compatible persistence remains optional.
- Walk through the boundary between SQL aggregation and pandas-derived metrics.
- Explain why standardization is applied before k-means and why a fixed random state is useful for reproducibility.
- Clarify that `retained` means repeat purchases on more than one distinct date, not cohort retention.
- Describe the API startup trade-off: the complete feature table is built synchronously when the application is created.
- Discuss the cache fallback: CSV content can be written to a `.parquet`-named path when parquet support is unavailable, with a reader fallback compensating for it.

## Challenges and trade-offs

The implementation balances offline reproducibility against richer infrastructure. SQLite keeps the tested path self-contained, but Mongo persistence has no mocked integration coverage and is not exposed by the CLI. The compact retention definition is easy to compute but analytically limited. The Streamlit test confirms importability and a callable entry point, but does not execute the UI with mocked Streamlit calls. The current tests also leave exact semantics for several metrics and complete segment coverage less protected than a production test suite would require. [evidence: retail_c360/core.py] [evidence: tests/test_core.py]

## Description options

- "Built a local Python Customer 360 pipeline that fetches UCI Online Retail data, aggregates invoice metrics with SQLAlchemy and SQLite, computes RFM features, applies deterministic k-means segmentation, and serves results through FastAPI and Streamlit." [evidence: retail_c360/core.py] [evidence: retail_c360/api.py] [evidence: retail_c360/streamlit_app.py]
- "Implemented an evidence-tested retail analytics workflow spanning dataset ingestion, customer feature engineering, read-only APIs, and a code-defined exploration UI." [evidence: retail_c360/cli.py] [evidence: tests/test_core.py]

## Resume bullet options

- Built a Python Customer 360 workflow for UCI Online Retail transactions, combining schema-validated ingestion, SQLAlchemy/SQLite aggregation, RFM scoring, and standardized k-means customer segmentation. [evidence: retail_c360/core.py]
- Exposed customer revenue, retention indicator, frequency, value, and segment outputs through a read-only FastAPI service and a code-built Streamlit interface. [evidence: retail_c360/api.py] [evidence: retail_c360/streamlit_app.py]
- Added a local CLI cache-and-report workflow plus pytest coverage for synthetic feature construction, API routes, UCI fetch invocation, and Streamlit module callability. [evidence: retail_c360/cli.py] [evidence: tests/test_core.py]

No bullet should claim model quality, commercial performance, production authentication, production scale, or cohort-retention analysis; those claims are not supported by the implementation or saved evidence.