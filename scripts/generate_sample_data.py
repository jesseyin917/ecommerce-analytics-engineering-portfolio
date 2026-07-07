import csv
import random
from datetime import date, timedelta
from pathlib import Path


RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

random.seed(42)

CHANNELS = ["organic", "paid_search", "paid_social", "email", "affiliate", "direct"]
REGIONS = ["NSW", "VIC", "QLD", "WA", "SA", "TAS", "ACT", "NT"]
PAYMENT_METHODS = ["card", "paypal", "afterpay", "gift_card"]
ORDER_STATUS = ["completed", "completed", "completed", "completed", "refunded", "cancelled"]

PRODUCTS = [
    ("P001", "Everyday Backpack", "Accessories", 89.0, 42.0),
    ("P002", "Wireless Keyboard", "Electronics", 129.0, 69.0),
    ("P003", "Noise Cancelling Earbuds", "Electronics", 179.0, 91.0),
    ("P004", "Running Shoes", "Footwear", 149.0, 76.0),
    ("P005", "Yoga Mat", "Fitness", 59.0, 22.0),
    ("P006", "Insulated Bottle", "Accessories", 39.0, 14.0),
    ("P007", "Desk Lamp", "Home Office", 79.0, 31.0),
    ("P008", "Standing Desk Converter", "Home Office", 249.0, 138.0),
    ("P009", "Training Hoodie", "Apparel", 95.0, 41.0),
    ("P010", "Merino T-shirt", "Apparel", 69.0, 28.0),
]


def write_csv(name, rows, fieldnames):
    with (RAW_DIR / name).open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def weighted_choice(options):
    return random.choice(options)


def main():
    start_date = date(2025, 1, 1)
    end_date = date(2026, 6, 30)
    days = (end_date - start_date).days

    customers = []
    for customer_id in range(1, 1201):
        signup_date = start_date + timedelta(days=random.randint(0, days - 30))
        customers.append(
            {
                "customer_id": f"C{customer_id:05d}",
                "signup_date": signup_date.isoformat(),
                "acquisition_channel": weighted_choice(CHANNELS),
                "region": weighted_choice(REGIONS),
                "age_band": weighted_choice(["18-24", "25-34", "35-44", "45-54", "55+"]),
            }
        )

    products = [
        {
            "product_id": product_id,
            "product_name": name,
            "category": category,
            "unit_price": price,
            "unit_cost": cost,
        }
        for product_id, name, category, price, cost in PRODUCTS
    ]

    orders = []
    order_items = []
    web_events = []

    for order_number in range(1, 4201):
        customer = random.choice(customers)
        customer_signup = date.fromisoformat(customer["signup_date"])
        order_date = customer_signup + timedelta(days=random.randint(0, max(1, (end_date - customer_signup).days)))
        status = weighted_choice(ORDER_STATUS)
        order_id = f"O{order_number:06d}"

        orders.append(
            {
                "order_id": order_id,
                "customer_id": customer["customer_id"],
                "order_date": order_date.isoformat(),
                "status": status,
                "payment_method": weighted_choice(PAYMENT_METHODS),
                "marketing_channel": weighted_choice(CHANNELS),
            }
        )

        item_count = random.choices([1, 2, 3, 4], weights=[55, 30, 12, 3])[0]
        for item_number in range(1, item_count + 1):
            product = random.choice(products)
            quantity = random.choices([1, 2, 3], weights=[82, 15, 3])[0]
            discount_rate = random.choices([0.0, 0.05, 0.10, 0.20], weights=[70, 12, 12, 6])[0]
            order_items.append(
                {
                    "order_item_id": f"{order_id}-{item_number}",
                    "order_id": order_id,
                    "product_id": product["product_id"],
                    "quantity": quantity,
                    "unit_price": product["unit_price"],
                    "discount_rate": discount_rate,
                }
            )

        session_count = random.randint(1, 5)
        for session_number in range(session_count):
            event_date = order_date - timedelta(days=random.randint(0, 14))
            web_events.append(
                {
                    "event_id": f"E{order_number:06d}-{session_number + 1}",
                    "customer_id": customer["customer_id"],
                    "event_date": event_date.isoformat(),
                    "channel": weighted_choice(CHANNELS),
                    "event_type": weighted_choice(["page_view", "product_view", "add_to_cart", "checkout_start"]),
                }
            )

    write_csv("customers.csv", customers, ["customer_id", "signup_date", "acquisition_channel", "region", "age_band"])
    write_csv("products.csv", products, ["product_id", "product_name", "category", "unit_price", "unit_cost"])
    write_csv("orders.csv", orders, ["order_id", "customer_id", "order_date", "status", "payment_method", "marketing_channel"])
    write_csv("order_items.csv", order_items, ["order_item_id", "order_id", "product_id", "quantity", "unit_price", "discount_rate"])
    write_csv("web_events.csv", web_events, ["event_id", "customer_id", "event_date", "channel", "event_type"])

    print(f"Generated raw CSV files in {RAW_DIR}")


if __name__ == "__main__":
    main()
