# Ecommerce Analytics Report

## Executive Summary

The ecommerce business generated **$611,992** in net revenue from **2,805 completed orders**, with an average order value of **$218**. Gross margin reached **$305,555**, indicating that the current product mix has a healthy contribution after product cost.

The strongest revenue channel is **organic**, contributing **$108,998** in net revenue. The highest purchaser-rate channel is **direct** at **94.7%**, which suggests that acquisition quality is not only about volume.

Returning customers contribute **61.1%** of completed-order revenue, so retention and repeat purchase activity are major drivers of performance. Month-1 cohort retention averages **19.8%**, leaving room to improve post-purchase lifecycle campaigns.

## Key Metrics

| Metric | Value |
|---|---:|
| Total orders | 4,200 |
| Completed orders | 2,805 |
| Refunded orders | 689 |
| Cancelled orders | 706 |
| Net revenue | $611,992 |
| Gross margin | $305,555 |
| Average order value | $218 |

## Revenue Trend

![Monthly net revenue](https://raw.githubusercontent.com/jesseyin917/ecommerce-analytics-engineering-portfolio/main/dashboard/monthly_net_revenue.png)

Monthly revenue is generated from completed orders only. This chart is useful for monitoring growth, seasonality, and unusual revenue dips that may require deeper investigation.

## Channel Performance

![Channel net revenue](https://raw.githubusercontent.com/jesseyin917/ecommerce-analytics-engineering-portfolio/main/dashboard/channel_net_revenue.png)

| Channel | Customers | Purchasing Customers | Completed Orders | Net Revenue | Purchaser Rate |
|---|---:|---:|---:|---:|---:|
| organic | 205 | 192 | 504 | $108,998 | 93.7% |
| affiliate | 209 | 187 | 475 | $107,736 | 89.5% |
| email | 198 | 174 | 486 | $107,443 | 87.9% |
| paid_search | 207 | 178 | 489 | $101,228 | 86.0% |
| direct | 208 | 197 | 462 | $98,075 | 94.7% |
| paid_social | 173 | 158 | 389 | $88,512 | 91.3% |

**Insight:** organic leads on total revenue, but direct has the strongest purchaser rate. Marketing should compare cost per acquired customer before reallocating spend, because a lower-revenue channel can still be more efficient if acquisition costs are lower.

## Customer Segmentation

![Customer segments](https://raw.githubusercontent.com/jesseyin917/ecommerce-analytics-engineering-portfolio/main/dashboard/customer_segments.png)

| Segment | Customers |
|---|---:|
| repeat | 555 |
| one_time | 276 |
| high_value | 255 |
| no_purchase | 114 |

**Insight:** The customer base contains a meaningful repeat-purchase group, but there are still **276 one-time customers** and **114 no-purchase customers**. These groups should be targeted with onboarding, first-purchase, and second-purchase campaigns.

## New vs Returning Customer Revenue

| Customer Order Type | Orders | Net Revenue | Gross Margin |
|---|---:|---:|---:|
| returning_customer | 1,719 | $373,761 | $186,957 |
| new_customer | 1,086 | $238,231 | $118,598 |

**Insight:** Returning customers account for **61.1%** of completed-order revenue. This supports prioritising retention work such as email journeys, replenishment reminders, loyalty offers, and product recommendation campaigns.

## Product Category Margin

![Category gross margin](https://raw.githubusercontent.com/jesseyin917/ecommerce-analytics-engineering-portfolio/main/dashboard/category_gross_margin.png)

| Category | Units Sold | Gross Revenue | Gross Margin |
|---|---:|---:|---:|
| Electronics | 1,147 | $173,571 | $80,898 |
| Home Office | 1,091 | $171,455 | $80,282 |
| Apparel | 1,121 | $89,158 | $50,321 |
| Accessories | 1,106 | $68,086 | $37,454 |
| Footwear | 536 | $77,487 | $36,751 |
| Fitness | 563 | $32,235 | $19,849 |

**Insight:** **Electronics** is the leading category by gross margin. Merchandising and paid campaigns should prioritise categories with both strong margin and repeat-purchase potential, not only high revenue.

## Cohort Retention

| Cohort Month | Cohort Customers | Month 1 Active Customers | Month 1 Retention |
|---|---:|---:|---:|
| 2025-01-01 | 3 | 0 | 0.0% |
| 2025-02-01 | 8 | 1 | 12.5% |
| 2025-03-01 | 16 | 2 | 12.5% |
| 2025-04-01 | 23 | 4 | 17.4% |
| 2025-05-01 | 39 | 5 | 12.8% |
| 2025-06-01 | 41 | 5 | 12.2% |
| 2025-07-01 | 36 | 3 | 8.3% |
| 2025-08-01 | 63 | 5 | 7.9% |
| 2025-09-01 | 58 | 14 | 24.1% |
| 2025-10-01 | 73 | 11 | 15.1% |
| 2025-11-01 | 77 | 13 | 16.9% |
| 2025-12-01 | 84 | 12 | 14.3% |
| 2026-01-01 | 87 | 17 | 19.5% |
| 2026-02-01 | 80 | 24 | 30.0% |
| 2026-03-01 | 95 | 30 | 31.6% |
| 2026-04-01 | 118 | 47 | 39.8% |
| 2026-05-01 | 109 | 67 | 61.5% |

**Insight:** Average month-1 retention is **19.8%**. If this were a real business, the next analysis should compare retention by acquisition channel, first product category, discount level, and first-order basket size.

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
