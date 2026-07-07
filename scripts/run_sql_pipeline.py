import csv
import sqlite3
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
DB_PATH = PROJECT_DIR / "ecommerce.db"

SOURCE_TABLES = {
    "raw_customers": "customers.csv",
    "raw_products": "products.csv",
    "raw_orders": "orders.csv",
    "raw_order_items": "order_items.csv",
    "raw_web_events": "web_events.csv",
}

SQL_MODEL_DIRS = [
    PROJECT_DIR / "models" / "staging",
    PROJECT_DIR / "models" / "marts",
]

EXPORT_MODELS = [
    "dim_customers",
    "fct_orders",
    "mart_daily_revenue",
    "mart_customer_cohorts",
    "mart_channel_performance",
]


def load_csv(conn, table_name, csv_name):
    csv_path = RAW_DIR / csv_name
    with csv_path.open(newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames or []
        conn.execute(f"DROP TABLE IF EXISTS {table_name}")
        conn.execute(
            f"CREATE TABLE {table_name} ({', '.join([column + ' TEXT' for column in columns])})"
        )
        placeholders = ", ".join(["?"] * len(columns))
        conn.executemany(
            f"INSERT INTO {table_name} VALUES ({placeholders})",
            ([row[column] for column in columns] for row in reader),
        )


def run_sql_models(conn):
    for model_dir in SQL_MODEL_DIRS:
        for sql_file in sorted(model_dir.glob("*.sql")):
            sql = sql_file.read_text()
            conn.executescript(sql)
            print(f"Built {sql_file.relative_to(PROJECT_DIR)}")


def export_table(conn, table_name):
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    cursor = conn.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    columns = [description[0] for description in cursor.description]
    output_path = PROCESSED_DIR / f"{table_name}.csv"
    with output_path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(columns)
        writer.writerows(rows)
    print(f"Exported {output_path.relative_to(PROJECT_DIR)}")


def main():
    if not all((RAW_DIR / csv_name).exists() for csv_name in SOURCE_TABLES.values()):
        raise SystemExit("Raw CSV files are missing. Run scripts/generate_sample_data.py first.")

    conn = sqlite3.connect(DB_PATH)
    try:
        for table_name, csv_name in SOURCE_TABLES.items():
            load_csv(conn, table_name, csv_name)
            print(f"Loaded {csv_name} into {table_name}")

        run_sql_models(conn)

        for model in EXPORT_MODELS:
            export_table(conn, model)

        conn.commit()
    finally:
        conn.close()

    print(f"Pipeline complete: {DB_PATH}")


if __name__ == "__main__":
    main()
