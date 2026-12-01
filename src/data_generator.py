
import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

suppliers = [
    "AutoParts GmbH",
    "Global Components AG",
    "Precision Motors Ltd",
    "EuroTech Manufacturing",
    "Advanced Materials Co",
    "Continental Supply Ltd",
    "FutureDrive Systems",
    "Prime Industrial GmbH",
]

products = [
    "Brake Systems",
    "Engine Components",
    "Electronic Sensors",
    "Battery Modules",
    "Transmission Parts",
    "Steering Systems",
]

orders = []
start_date = datetime(2026, 1, 1)

for order_id in range(1, 501):
    supplier = random.choice(suppliers)
    product = random.choice(products)

    order_date = start_date + timedelta(days=random.randint(0, 330))
    planned_days = random.randint(5, 25)
    planned_date = order_date + timedelta(days=planned_days)

    delay = random.choices(
        [-5, -2, 0, 1, 3, 5, 10, 15],
        weights=[5, 10, 35, 15, 15, 10, 7, 3]
    )[0]

    actual_date = planned_date + timedelta(days=delay)
    quantity = random.randint(50, 1000)
    unit_cost = round(random.uniform(10, 500), 2)

    orders.append({
        "order_id": order_id,
        "supplier": supplier,
        "product": product,
        "order_date": order_date.date(),
        "planned_delivery": planned_date.date(),
        "actual_delivery": actual_date.date(),
        "quantity": quantity,
        "unit_cost_eur": unit_cost,
        "order_value_eur": round(quantity * unit_cost, 2),
        "delay_days": delay,
        "on_time": delay <= 0,
    })

orders_df = pd.DataFrame(orders)

inventory = []

for product in products:
    stock = random.randint(100, 5000)
    reorder_level = random.randint(500, 1500)
    unit_cost = round(random.uniform(10, 500), 2)

    inventory.append({
        "product": product,
        "stock_quantity": stock,
        "reorder_level": reorder_level,
        "unit_cost_eur": unit_cost,
        "inventory_value_eur": round(stock * unit_cost, 2),
        "reorder_required": stock < reorder_level,
    })

inventory_df = pd.DataFrame(inventory)

orders_df.to_csv(DATA_DIR / "orders.csv", index=False)
inventory_df.to_csv(DATA_DIR / "inventory.csv", index=False)

print("Dataset generated successfully!")
print(f"Purchase orders: {len(orders_df)}")
print(f"Inventory records: {len(inventory_df)}")
print(f"Suppliers: {orders_df['supplier'].nunique()}")
print(f"Products: {orders_df['product'].nunique()}")
