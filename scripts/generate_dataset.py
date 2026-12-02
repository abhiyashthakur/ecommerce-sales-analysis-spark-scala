#!/usr/bin/env python3
"""Generate the project's deterministic, fictional e-commerce CSV dataset."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "sales_data.csv"
RNG = random.Random(20250308)

PRODUCTS = [
    ("Wireless Mouse", "Electronics", 24.99, 16),
    ("Bluetooth Headphones", "Electronics", 69.99, 13),
    ("USB-C Charger", "Electronics", 19.99, 15),
    ("Smart Watch", "Electronics", 119.99, 7),
    ("Laptop Stand", "Electronics", 39.99, 8),
    ("Cotton T-Shirt", "Clothing", 18.50, 15),
    ("Running Shoes", "Clothing", 74.00, 12),
    ("Denim Jeans", "Clothing", 49.50, 10),
    ("Ceramic Mug Set", "Home & Kitchen", 22.00, 12),
    ("Stainless Water Bottle", "Home & Kitchen", 25.00, 11),
    ("Desk Lamp", "Home & Kitchen", 34.99, 9),
    ("Yoga Mat", "Sports", 29.99, 10),
    ("Resistance Bands", "Sports", 16.99, 10),
    ("Python Programming Guide", "Books", 32.00, 8),
    ("Data Science Handbook", "Books", 45.00, 7),
]
CITIES = [
    "Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai", "Pune",
    "Kolkata", "Ahmedabad", "Jaipur", "Lucknow",
]
PRODUCT_WEIGHTS = [row[3] for row in PRODUCTS]


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    first_day = date(2024, 1, 1)

    with OUTPUT.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow([
            "OrderID", "OrderDate", "CustomerID", "ProductName", "Category",
            "Quantity", "UnitPrice", "Revenue", "City",
        ])

        # 25 dated order lines per month gives a balanced, full-year teaching dataset.
        order_number = 1
        for month in range(12):
            month_start = date(2024, month + 1, 1)
            month_end = date(2025, 1, 1) if month == 11 else date(2024, month + 2, 1)
            days_in_month = (month_end - month_start).days
            for _ in range(25):
                order_date = month_start + timedelta(days=RNG.randrange(days_in_month))
                product = RNG.choices(PRODUCTS, weights=PRODUCT_WEIGHTS, k=1)[0]
                name, category, unit_price, _weight = product
                quantity = RNG.choices([1, 2, 3, 4], weights=[48, 31, 15, 6], k=1)[0]
                # Slight Q4 uplift provides a believable seasonal pattern without hardcoding results.
                if month >= 9 and RNG.random() < 0.18:
                    quantity += 1
                revenue = round(quantity * unit_price, 2)
                customer_number = RNG.randrange(1, 151)
                writer.writerow([
                    f"ORD{order_number:04d}",
                    order_date.isoformat(),
                    f"CUST{customer_number:04d}",
                    name,
                    category,
                    quantity,
                    f"{unit_price:.2f}",
                    f"{revenue:.2f}",
                    RNG.choice(CITIES),
                ])
                order_number += 1

    print(f"Wrote {order_number - 1} records to {OUTPUT}")


if __name__ == "__main__":
    main()
