import sqlite3
import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_DIR / "ecommerce.db"
DOCS_DIR = PROJECT_DIR / "docs"
DASHBOARD_DIR = PROJECT_DIR / "dashboard"
DOCS_ASSETS_DIR = DOCS_DIR / "assets"
REPORT_PATH = DOCS_DIR / "analysis_report.md"


def query(conn, sql):
    return pd.read_sql_query(sql, conn)


def money(value):
    return f"${value:,.0f}"


def pct(value):
    return f"{value * 100:.1f}%"


def save_bar_chart(df, x_col, y_col, title, ylabel, filename):
    plt.figure(figsize=(9, 5))
    plt.bar(df[x_col], df[y_col], color="#2f6f73")
    plt.title(title)
    plt.ylabel(ylabel)
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    output_path = DASHBOARD_DIR / filename
    plt.savefig(output_path, dpi=160)
    plt.close()
    shutil.copy2(output_path, DOCS_ASSETS_DIR / filename)
    return output_path


def save_line_chart(df, x_col, y_col, title, ylabel, filename):
    plt.figure(figsize=(10, 5))
    plt.plot(pd.to_datetime(df[x_col]), df[y_col], color="#5b4b8a", linewidth=2)
    plt.title(title)
    plt.ylabel(ylabel)
    plt.xlabel("")
    plt.tight_layout()
    output_path = DASHBOARD_DIR / filename
    plt.savefig(output_path, dpi=160)
    plt.close()
    shutil.copy2(output_path, DOCS_ASSETS_DIR / filename)
    return output_path


def main():
    if not DB_PATH.exists():
        raise SystemExit("ecommerce.db is missing. Run scripts/run_sql_pipeline.py first.")

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        summary = query(
            conn,
            """
            SELECT
                COUNT(*) AS total_orders,
                SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_orders,
                SUM(CASE WHEN status = 'refunded' THEN 1 ELSE 0 END) AS refunded_orders,
                SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
                ROUND(SUM(net_revenue), 2) AS net_revenue,
                ROUND(SUM(gross_margin), 2) AS gross_margin,
                ROUND(SUM(net_revenue) / NULLIF(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END), 0), 2) AS average_order_value
            FROM fct_orders;
            """,
        ).iloc[0]

        monthly_revenue = query(
            conn,
            """
            SELECT
                order_month,
                ROUND(SUM(net_revenue), 2) AS net_revenue,
                COUNT(CASE WHEN status = 'completed' THEN order_id END) AS completed_orders,
                ROUND(SUM(gross_margin), 2) AS gross_margin
            FROM fct_orders
            GROUP BY order_month
            ORDER BY order_month;
            """,
        )

        channel = query(
            conn,
            """
            SELECT
                acquisition_channel,
                acquired_customers,
                purchasing_customers,
                completed_orders,
                net_revenue,
                gross_margin,
                revenue_per_acquired_customer,
                purchaser_rate
            FROM mart_channel_performance
            ORDER BY net_revenue DESC;
            """,
        )

        customer_segments = query(
            conn,
            """
            SELECT
                customer_segment,
                COUNT(*) AS customers
            FROM dim_customers
            GROUP BY customer_segment
            ORDER BY customers DESC;
            """,
        )

        new_returning = query(
            conn,
            """
            SELECT
                customer_order_type,
                COUNT(*) AS orders,
                ROUND(SUM(net_revenue), 2) AS net_revenue,
                ROUND(SUM(gross_margin), 2) AS gross_margin
            FROM fct_orders
            WHERE status = 'completed'
            GROUP BY customer_order_type
            ORDER BY net_revenue DESC;
            """,
        )

        category = query(
            conn,
            """
            SELECT
                p.category,
                SUM(oi.quantity) AS units_sold,
                ROUND(SUM(oi.gross_item_revenue), 2) AS gross_revenue,
                ROUND(SUM(oi.quantity * p.unit_cost), 2) AS product_cost,
                ROUND(SUM(oi.gross_item_revenue) - SUM(oi.quantity * p.unit_cost), 2) AS gross_margin
            FROM stg_order_items oi
            INNER JOIN stg_products p
                ON oi.product_id = p.product_id
            INNER JOIN stg_orders o
                ON oi.order_id = o.order_id
            WHERE o.status = 'completed'
            GROUP BY p.category
            ORDER BY gross_margin DESC;
            """,
        )

        cohort_month_1 = query(
            conn,
            """
            WITH max_order AS (
                SELECT MAX(order_date) AS max_order_date
                FROM fct_orders
            ),
            cohort_size AS (
                SELECT
                    cohort_month,
                    active_customers AS cohort_customers
                FROM mart_customer_cohorts
                WHERE months_since_first_order = 0
            )
            SELECT
                c.cohort_month,
                c.cohort_customers,
                COALESCE(m1.active_customers, 0) AS month_1_active_customers,
                ROUND(COALESCE(m1.active_customers, 0) * 1.0 / NULLIF(c.cohort_customers, 0), 3) AS month_1_retention
            FROM cohort_size c
            LEFT JOIN mart_customer_cohorts m1
                ON c.cohort_month = m1.cohort_month
                AND m1.months_since_first_order = 1
            CROSS JOIN max_order
            WHERE DATE(c.cohort_month, '+2 months', '-1 day') <= max_order.max_order_date
            ORDER BY c.cohort_month;
            """,
        )

    revenue_chart = save_line_chart(
        monthly_revenue,
        "order_month",
        "net_revenue",
        "Monthly Net Revenue",
        "Net revenue",
        "monthly_net_revenue.png",
    )
    channel_chart = save_bar_chart(
        channel,
        "acquisition_channel",
        "net_revenue",
        "Net Revenue by Acquisition Channel",
        "Net revenue",
        "channel_net_revenue.png",
    )
    segment_chart = save_bar_chart(
        customer_segments,
        "customer_segment",
        "customers",
        "Customer Segments",
        "Customers",
        "customer_segments.png",
    )
    category_chart = save_bar_chart(
        category,
        "category",
        "gross_margin",
        "Gross Margin by Product Category",
        "Gross margin",
        "category_gross_margin.png",
    )

    top_channel = channel.iloc[0]
    best_quality_channel = channel.sort_values("purchaser_rate", ascending=False).iloc[0]
    top_category = category.iloc[0]
    returning_revenue = new_returning.loc[
        new_returning["customer_order_type"] == "returning_customer", "net_revenue"
    ].sum()
    new_revenue = new_returning.loc[
        new_returning["customer_order_type"] == "new_customer", "net_revenue"
    ].sum()
    returning_share = returning_revenue / (returning_revenue + new_revenue)
    average_m1_retention = cohort_month_1["month_1_retention"].mean()

    report = f"""# Ecommerce Analytics Report

## Executive Summary

The ecommerce business generated **{money(summary.net_revenue)}** in net revenue from **{int(summary.completed_orders):,} completed orders**, with an average order value of **{money(summary.average_order_value)}**. Gross margin reached **{money(summary.gross_margin)}**, indicating that the current product mix has a healthy contribution after product cost.

The strongest revenue channel is **{top_channel.acquisition_channel}**, contributing **{money(top_channel.net_revenue)}** in net revenue. The highest purchaser-rate channel is **{best_quality_channel.acquisition_channel}** at **{pct(best_quality_channel.purchaser_rate)}**, which suggests that acquisition quality is not only about volume.

Returning customers contribute **{pct(returning_share)}** of completed-order revenue, so retention and repeat purchase activity are major drivers of performance. Month-1 cohort retention averages **{pct(average_m1_retention)}**, leaving room to improve post-purchase lifecycle campaigns.

## Key Metrics

| Metric | Value |
|---|---:|
| Total orders | {int(summary.total_orders):,} |
| Completed orders | {int(summary.completed_orders):,} |
| Refunded orders | {int(summary.refunded_orders):,} |
| Cancelled orders | {int(summary.cancelled_orders):,} |
| Net revenue | {money(summary.net_revenue)} |
| Gross margin | {money(summary.gross_margin)} |
| Average order value | {money(summary.average_order_value)} |

## Revenue Trend

![Monthly net revenue](assets/{revenue_chart.name})

Monthly revenue is generated from completed orders only. This chart is useful for monitoring growth, seasonality, and unusual revenue dips that may require deeper investigation.

## Channel Performance

![Channel net revenue](assets/{channel_chart.name})

| Channel | Customers | Purchasing Customers | Completed Orders | Net Revenue | Purchaser Rate |
|---|---:|---:|---:|---:|---:|
"""

    for _, row in channel.iterrows():
        report += (
            f"| {row.acquisition_channel} | {int(row.acquired_customers):,} | "
            f"{int(row.purchasing_customers):,} | {int(row.completed_orders):,} | "
            f"{money(row.net_revenue)} | {pct(row.purchaser_rate)} |\n"
        )

    report += f"""
**Insight:** {top_channel.acquisition_channel} leads on total revenue, but {best_quality_channel.acquisition_channel} has the strongest purchaser rate. Marketing should compare cost per acquired customer before reallocating spend, because a lower-revenue channel can still be more efficient if acquisition costs are lower.

## Customer Segmentation

![Customer segments](assets/{segment_chart.name})

| Segment | Customers |
|---|---:|
"""

    for _, row in customer_segments.iterrows():
        report += f"| {row.customer_segment} | {int(row.customers):,} |\n"

    report += f"""
**Insight:** The customer base contains a meaningful repeat-purchase group, but there are still **{int(customer_segments.loc[customer_segments.customer_segment == 'one_time', 'customers'].sum()):,} one-time customers** and **{int(customer_segments.loc[customer_segments.customer_segment == 'no_purchase', 'customers'].sum()):,} no-purchase customers**. These groups should be targeted with onboarding, first-purchase, and second-purchase campaigns.

## New vs Returning Customer Revenue

| Customer Order Type | Orders | Net Revenue | Gross Margin |
|---|---:|---:|---:|
"""

    for _, row in new_returning.iterrows():
        report += (
            f"| {row.customer_order_type} | {int(row.orders):,} | "
            f"{money(row.net_revenue)} | {money(row.gross_margin)} |\n"
        )

    report += f"""
**Insight:** Returning customers account for **{pct(returning_share)}** of completed-order revenue. This supports prioritising retention work such as email journeys, replenishment reminders, loyalty offers, and product recommendation campaigns.

## Product Category Margin

![Category gross margin](assets/{category_chart.name})

| Category | Units Sold | Gross Revenue | Gross Margin |
|---|---:|---:|---:|
"""

    for _, row in category.iterrows():
        report += (
            f"| {row.category} | {int(row.units_sold):,} | "
            f"{money(row.gross_revenue)} | {money(row.gross_margin)} |\n"
        )

    report += f"""
**Insight:** **{top_category.category}** is the leading category by gross margin. Merchandising and paid campaigns should prioritise categories with both strong margin and repeat-purchase potential, not only high revenue.

## Cohort Retention

| Cohort Month | Cohort Customers | Month 1 Active Customers | Month 1 Retention |
|---|---:|---:|---:|
"""

    for _, row in cohort_month_1.iterrows():
        report += (
            f"| {row.cohort_month} | {int(row.cohort_customers):,} | "
            f"{int(row.month_1_active_customers):,} | {pct(row.month_1_retention)} |\n"
        )

    report += f"""
**Insight:** Average month-1 retention is **{pct(average_m1_retention)}**. If this were a real business, the next analysis should compare retention by acquisition channel, first product category, discount level, and first-order basket size.

## Recommendations

1. Invest in lifecycle marketing for one-time customers, because returning customers already generate the majority of revenue.
2. Evaluate channel efficiency with acquisition cost data before scaling spend. Revenue and purchaser rate should be read together.
3. Promote high-margin categories in retention campaigns rather than focusing only on top-line revenue.
4. Add refund reason and delivery SLA data to explain refund/cancellation behaviour.
5. Extend the model with product-level repeat purchase and cohort-by-channel analysis.

## How This Analysis Was Produced

The analysis was generated from SQL marts built by `scripts/run_sql_pipeline.py`, then summarised by `scripts/generate_analysis_report.py`.

Core analytical tables:

- `fct_orders`
- `dim_customers`
- `mart_daily_revenue`
- `mart_customer_cohorts`
- `mart_channel_performance`
"""

    REPORT_PATH.write_text(report)
    print(f"Wrote {REPORT_PATH.relative_to(PROJECT_DIR)}")
    print(f"Wrote charts to {DASHBOARD_DIR.relative_to(PROJECT_DIR)}")


if __name__ == "__main__":
    main()
