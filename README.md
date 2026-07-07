# Ecommerce Analytics Engineering Portfolio

This project is a job-ready analytics portfolio project for Data Analyst and Junior Analytics Engineer roles.

It demonstrates an end-to-end workflow:

1. Generate realistic ecommerce raw data.
2. Load raw CSV files into a local analytical database.
3. Build staging and mart models with SQL.
4. Produce business-ready datasets for dashboarding.
5. Document the metric logic and business insights clearly.

## Business Scenario

An online retailer wants to understand revenue performance, customer retention, product mix, and marketing channel quality. The analytics team needs reliable datasets that can support recurring reporting and ad hoc analysis.

## Key Questions

- Which channels bring the highest-value customers?
- How much revenue is driven by new vs returning customers?
- Which product categories contribute most to margin?
- What does customer retention look like by acquisition month?
- Which orders are refunded or cancelled, and how does that affect net revenue?

## Project Structure

```text
data/
  raw/            Source-style CSV files
  processed/      Exported analytical datasets
models/
  staging/        Cleaned source models
  marts/          Business-facing fact and dimension models
scripts/          Data generation and pipeline runners
dashboard/        BI screenshots or dashboard files
docs/             Metric definitions and resume notes
```

## Quick Start

Run the project from this folder:

```bash
python3 scripts/generate_sample_data.py
python3 scripts/run_sql_pipeline.py
python3 scripts/generate_analysis_report.py
```

The pipeline creates:

- `ecommerce.db`
- `data/processed/dim_customers.csv`
- `data/processed/fct_orders.csv`
- `data/processed/mart_daily_revenue.csv`
- `data/processed/mart_customer_cohorts.csv`
- `data/processed/mart_channel_performance.csv`

## Analysis Outputs

The analysis report is available at [`docs/analysis_report.md`](docs/analysis_report.md).

It includes:

- Executive summary
- Revenue trend analysis
- Channel performance analysis
- Customer segmentation
- New vs returning customer revenue
- Product category margin analysis
- Cohort retention analysis
- Business recommendations

Charts are exported to [`dashboard/`](dashboard/).

## Skills Demonstrated

- SQL data modelling
- Data cleaning and validation
- KPI design
- Customer segmentation
- Cohort analysis
- Revenue and margin analytics
- Reproducible Git-based project workflow

## Next Roadmap

- Add dbt + DuckDB implementation.
- Add tests for primary keys, accepted values, and revenue reconciliation.
- Build a Power BI or Evidence dashboard.
- Add a written insight report with screenshots.
