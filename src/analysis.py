
import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("data/supply_chain.db")



def create_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    orders = pd.read_csv("data/orders.csv")
    inventory = pd.read_csv("data/inventory.csv")

    with sqlite3.connect(DB_PATH) as connection:
        # Remove existing tables before rebuilding them
        connection.execute("DROP TABLE IF EXISTS orders")
        connection.execute("DROP TABLE IF EXISTS inventory")

        orders.to_sql(
            "orders", connection, if_exists="fail", index=False
        )
        inventory.to_sql(
            "inventory", connection, if_exists="fail", index=False
        )

    print("SQL database created successfully!")



def get_kpis():
    with sqlite3.connect(DB_PATH) as connection:
        query = """
        SELECT
            COUNT(*) AS total_orders,
            ROUND(100.0 * SUM(CASE WHEN on_time = 1 THEN 1 ELSE 0 END)
                / COUNT(*), 2) AS on_time_percentage,
            SUM(CASE WHEN delay_days > 0 THEN 1 ELSE 0 END)
                AS delayed_orders,
            ROUND(AVG(CASE WHEN delay_days > 0 THEN delay_days END), 2)
                AS average_delay_days,
            ROUND(SUM(order_value_eur), 2) AS total_order_value
        FROM orders
        """
        return pd.read_sql_query(query, connection)


def get_supplier_performance():
    with sqlite3.connect(DB_PATH) as connection:
        query = """
        SELECT
            supplier,
            COUNT(*) AS total_orders,
            ROUND(100.0 * SUM(CASE WHEN on_time = 1 THEN 1 ELSE 0 END)
                / COUNT(*), 2) AS on_time_percentage,
            ROUND(AVG(CASE WHEN delay_days > 0 THEN delay_days END), 2)
                AS average_delay_days,
            ROUND(SUM(order_value_eur), 2) AS total_order_value
        FROM orders
        GROUP BY supplier
        ORDER BY on_time_percentage DESC
        """
        return pd.read_sql_query(query, connection)


def get_inventory():
    with sqlite3.connect(DB_PATH) as connection:
        return pd.read_sql_query(
            "SELECT * FROM inventory ORDER BY inventory_value_eur DESC",
            connection
        )


if __name__ == "__main__":
    create_database()
    print("\nOverall KPIs:")
    print(get_kpis().to_string(index=False))
    print("\nSupplier performance:")
    print(get_supplier_performance().to_string(index=False))
