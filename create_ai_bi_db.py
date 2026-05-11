import os
import random
from datetime import date, timedelta

import mysql.connector
from faker import Faker


fake = Faker()

# ---------------- CONFIG ----------------
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "shivammaurya")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "ai_bi_reports")
SEED_ROWS = int(os.getenv("SEED_ROWS", "5000"))
RESET_DATABASE = os.getenv("RESET_DATABASE", "true").lower() == "true"
# ----------------------------------------


def connect(database=None):
    config = {
        "host": DB_HOST,
        "user": DB_USER,
        "password": DB_PASSWORD,
    }
    if database:
        config["database"] = database
    return mysql.connector.connect(**config)


def create_tables(cursor):
    table_sql = [
        """CREATE TABLE IF NOT EXISTS users(
        user_id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(150) NOT NULL UNIQUE,
        role VARCHAR(50) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",

        """CREATE TABLE IF NOT EXISTS data_sources(
        source_id INT AUTO_INCREMENT PRIMARY KEY,
        source_name VARCHAR(120) NOT NULL,
        source_type VARCHAR(50) NOT NULL,
        connection_string TEXT,
        added_by INT NOT NULL,
        FOREIGN KEY (added_by) REFERENCES users(user_id))""",

        """CREATE TABLE IF NOT EXISTS datasets(
        dataset_id INT AUTO_INCREMENT PRIMARY KEY,
        dataset_name VARCHAR(150) NOT NULL,
        source_id INT NOT NULL,
        rows_count INT NOT NULL,
        columns_count INT NOT NULL,
        FOREIGN KEY (source_id) REFERENCES data_sources(source_id))""",

        """CREATE TABLE IF NOT EXISTS kpis(
        kpi_id INT AUTO_INCREMENT PRIMARY KEY,
        kpi_name VARCHAR(120) NOT NULL,
        formula TEXT NOT NULL,
        dataset_id INT NOT NULL,
        created_by INT NOT NULL,
        FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id),
        FOREIGN KEY (created_by) REFERENCES users(user_id))""",

        """CREATE TABLE IF NOT EXISTS reports(
        report_id INT AUTO_INCREMENT PRIMARY KEY,
        report_name VARCHAR(150) NOT NULL,
        dataset_id INT NOT NULL,
        generated_by INT NOT NULL,
        report_type VARCHAR(50) NOT NULL,
        status VARCHAR(50) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id),
        FOREIGN KEY (generated_by) REFERENCES users(user_id))""",

        """CREATE TABLE IF NOT EXISTS ai_insights(
        insight_id INT AUTO_INCREMENT PRIMARY KEY,
        report_id INT NOT NULL,
        insight_text TEXT NOT NULL,
        confidence_score DECIMAL(5,2) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (report_id) REFERENCES reports(report_id))""",

        """CREATE TABLE IF NOT EXISTS dashboards(
        dashboard_id INT AUTO_INCREMENT PRIMARY KEY,
        dashboard_name VARCHAR(120) NOT NULL,
        created_by INT NOT NULL,
        layout_json JSON,
        FOREIGN KEY (created_by) REFERENCES users(user_id))""",

        """CREATE TABLE IF NOT EXISTS query_history(
        query_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        natural_query TEXT NOT NULL,
        sql_generated TEXT NOT NULL,
        execution_time_ms INT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(user_id))""",

        """CREATE TABLE IF NOT EXISTS sales_data(
        id INT AUTO_INCREMENT PRIMARY KEY,
        region VARCHAR(50) NOT NULL,
        product VARCHAR(100) NOT NULL,
        category VARCHAR(100) NOT NULL,
        sales_amount DECIMAL(12,2) NOT NULL,
        profit DECIMAL(12,2) NOT NULL,
        quantity INT NOT NULL,
        customer VARCHAR(120) NOT NULL,
        channel VARCHAR(50) NOT NULL,
        sale_date DATE NOT NULL,
        INDEX idx_sales_region (region),
        INDEX idx_sales_product (product),
        INDEX idx_sales_date (sale_date))"""
    ]

    for sql in table_sql:
        cursor.execute(sql)


def seed_demo_data(cursor):
    users = [
        ("Admin User", "admin@bi.com", "admin"),
        ("Data Analyst", "analyst@bi.com", "analyst"),
        ("BI Manager", "manager@bi.com", "manager"),
    ]

    cursor.executemany(
        "INSERT INTO users(name,email,role) VALUES(%s,%s,%s)",
        users,
    )

    admin_id = 1
    analyst_id = 2

    cursor.execute(
        """
        INSERT INTO data_sources(source_name,source_type,connection_string,added_by)
        VALUES(%s,%s,%s,%s)
        """,
        ("Global Sales", "generated", "internal", admin_id),
    )
    source_id = cursor.lastrowid

    cursor.execute(
        """
        INSERT INTO datasets(dataset_name,source_id,rows_count,columns_count)
        VALUES(%s,%s,%s,%s)
        """,
        ("Sales Dataset", source_id, SEED_ROWS, 9),
    )
    dataset_id = cursor.lastrowid

    kpis = [
        ("Total Sales", "SUM(sales_amount)", dataset_id, analyst_id),
        ("Total Profit", "SUM(profit)", dataset_id, analyst_id),
        ("Avg Order Value", "AVG(sales_amount)", dataset_id, analyst_id),
        ("Units Sold", "SUM(quantity)", dataset_id, analyst_id),
        ("Profit Margin", "SUM(profit)/SUM(sales_amount)", dataset_id, analyst_id),
    ]

    cursor.executemany(
        "INSERT INTO kpis(kpi_name,formula,dataset_id,created_by) VALUES(%s,%s,%s,%s)",
        kpis,
    )

    report_ids = []
    for i in range(5):
        cursor.execute(
            """
            INSERT INTO reports(report_name,dataset_id,generated_by,report_type,status)
            VALUES(%s,%s,%s,%s,%s)
            """,
            (f"AI Sales Report {i + 1}", dataset_id, analyst_id, "AI", "generated"),
        )
        report_ids.append(cursor.lastrowid)

    insights = [
        "Sales are trending upward in the last quarter",
        "West region shows highest profit margin",
        "Electronics category drives 40% revenue",
        "Online channel outperforms retail stores",
        "Customer repeat rate increasing steadily",
    ]

    for report_id in report_ids:
        cursor.execute(
            """
            INSERT INTO ai_insights(report_id,insight_text,confidence_score)
            VALUES(%s,%s,%s)
            """,
            (report_id, random.choice(insights), round(random.uniform(80, 98), 2)),
        )

    cursor.execute(
        """
        INSERT INTO dashboards(dashboard_name,created_by,layout_json)
        VALUES(%s,%s,%s)
        """,
        ("Executive Dashboard", admin_id, "{}"),
    )

    for _ in range(20):
        cursor.execute(
            """
            INSERT INTO query_history(user_id,natural_query,sql_generated,execution_time_ms)
            VALUES(%s,%s,%s,%s)
            """,
            (
                analyst_id,
                "total sales by region",
                "SELECT region,SUM(sales_amount) FROM sales_data GROUP BY region",
                random.randint(50, 400),
            ),
        )

    seed_sales_data(cursor)


def seed_sales_data(cursor):
    regions = ["North", "South", "East", "West"]
    products = ["Laptop", "Phone", "Tablet", "Printer", "Camera", "Monitor"]
    categories = ["Electronics", "Accessories"]
    channels = ["Online", "Retail", "Distributor"]

    start_date = date.today() - timedelta(days=365)
    sales_rows = []

    for _ in range(SEED_ROWS):
        amount = round(random.uniform(50, 2000), 2)
        profit = round(amount * random.uniform(0.1, 0.35), 2)

        sales_rows.append((
            random.choice(regions),
            random.choice(products),
            random.choice(categories),
            amount,
            profit,
            random.randint(1, 10),
            fake.company(),
            random.choice(channels),
            start_date + timedelta(days=random.randint(0, 365)),
        ))

    cursor.executemany(
        """
        INSERT INTO sales_data(
            region,product,category,sales_amount,profit,quantity,customer,channel,sale_date
        ) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        sales_rows,
    )


def main():
    conn = connect()
    cursor = conn.cursor()

    try:
        print("Connected to MySQL")

        if RESET_DATABASE:
            cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")

        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.close()
        conn.close()

        conn = connect(DB_NAME)
        cursor = conn.cursor()

        create_tables(cursor)
        print("Tables created")

        print("Generating demo data...")
        seed_demo_data(cursor)

        conn.commit()
        print("Database + Smart BI seed data ready")
        print(f"Inserted {SEED_ROWS} sales rows")

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    main()
