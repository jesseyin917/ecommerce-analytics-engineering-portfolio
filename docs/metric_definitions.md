# Metric Definitions

## Net Revenue

Revenue from completed orders only.

```sql
CASE WHEN status = 'completed' THEN gross_revenue ELSE 0 END
```

## Gross Margin

Completed-order net revenue minus product cost.

```sql
net_revenue - product_cost
```

## Average Order Value

Net revenue divided by completed orders.

```sql
SUM(net_revenue) / COUNT(completed_orders)
```

## Customer Order Type

- `new_customer`: the customer's first completed order.
- `returning_customer`: any later completed order.

## Customer Segment

- `high_value`: 4 or more completed orders.
- `repeat`: 2 to 3 completed orders.
- `one_time`: 1 completed order.
- `no_purchase`: no completed order.

## Purchaser Rate

The share of acquired customers who placed at least one completed order.
