# Medicare Claims Analytics Lakehouse

## Summary
A modern data lakehouse built on public healthcare data. This project ingests CMS Medicare Part B provider claims and NPPES provider registry data through REST APIs, transforms them through bronze/silver/gold layers, validates data quality, and produces aggregated metrics for cost and utilization analysis. Designed to demonstrate end-to-end data engineering patterns in a compact, locally-runnable pipeline.

## Tech Stack
- **Languages**: Python 3.13
- **Data Processing**: Pandas, DuckDB
- **Data Quality**: Pandera (schema validation)
- **Storage**: Apache Parquet (columnar), CSV (exports)
- **APIs**: CMS Data API, NPPES NPI Registry
- **Progress Tracking**: tqdm

## Core Capabilities
- End-to-end ingestion from public REST APIs with retry logic
- Lakehouse layering pattern (bronze/silver/gold) with Parquet storage
- Data schema validation using Pandera
- SQL analytics with DuckDB views
- Automated aggregations for healthcare metrics

## Data sources
- CMS Medicare Physician & Other Practitioners (by Provider), 2023
  - API docs: https://data.cms.gov/provider-summary-by-type-of-service/medicare-physician-other-practitioners/medicare-physician-other-practitioners-by-provider/api-docs
- NPPES NPI Registry API
  - https://npiregistry.cms.hhs.gov/api/

## Architecture
1. **Bronze**: raw API extracts normalized to Parquet
2. **Silver**: cleaned, typed, and joined claims + provider metadata
3. **Gold**: metrics and aggregates for analysis

## Setup
1. Create a virtual environment and install dependencies:
   - `python -m venv .venv`
   - `source .venv/bin/activate`
   - `pip install -r requirements.txt`

2. Run the pipeline:
   - `python src/run_pipeline.py`

## Tuning the data volume
- Update `CMS_MAX_ROWS` and `NPPES_MAX_PROVIDERS` in `src/config.py` to control sample size.
- The default settings keep the dataset small for laptop runs.

## Outputs
- Parquet layers in `data/bronze`, `data/silver`, `data/gold`
- CSV extracts for quick viewing in `data/gold`
- DuckDB-ready schema for SQL analytics

## Example metrics
- Total Medicare payments by state
- Average payment per beneficiary by provider type
- Dual-eligible share by provider type

## Resume bullet (example)
- Built a healthcare claims lakehouse using CMS Part B + NPPES APIs, producing bronze/silver/gold Parquet layers with Pandera quality checks and DuckDB analytics for cost and utilization trends.
