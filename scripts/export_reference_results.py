#!/usr/bin/env python3
"""Export screenshot-friendly reference tables from the bundled synthetic CSV."""

import csv
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "sales_data.csv"
OUTPUT = ROOT / "results"


def write_table(filename, headers, rows):
    with (OUTPUT / filename).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(rows)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with SOURCE.open(newline="", encoding="utf-8") as file:
        sales = list(csv.DictReader(file))
    if not sales:
        raise ValueError(f"No data rows found in {SOURCE}")

    products = defaultdict(lambda: [0, 0.0, set()])
    categories = defaultdict(float)
    cities = defaultdict(lambda: [0, 0.0, set()])
    months = defaultdict(lambda: [0, 0.0, set()])
    orders = set()
    total_revenue = 0.0
    for row in sales:
        order_id = row["OrderID"]
        product = products[row["ProductName"]]
        quantity = int(row["Quantity"])
        revenue = float(row["Revenue"])
        month = row["OrderDate"][:7]

        product[0] += quantity
        product[1] += revenue
        product[2].add(order_id)
        categories[row["Category"]] += revenue
        cities[row["City"]][0] += 1
        cities[row["City"]][1] += revenue
        cities[row["City"]][2].add(order_id)
        months[month][0] += 1
        months[month][1] += revenue
        months[month][2].add(order_id)
        orders.add(order_id)
        total_revenue += revenue

    by_units = sorted(products.items(), key=lambda item: (-item[1][0], item[0]))
    by_revenue = sorted(products.items(), key=lambda item: (-item[1][1], item[0]))
    write_table(
        "top_selling_products.csv",
        ["ProductName", "UnitsSold", "ProductRevenue", "OrderCount"],
        [
            [name, values[0], f"{values[1]:.2f}", len(values[2])]
            for name, values in by_units[:10]
        ],
    )
    write_table(
        "product_revenue_ranking.csv",
        ["ProductName", "UnitsSold", "ProductRevenue", "OrderCount"],
        [
            [name, values[0], f"{values[1]:.2f}", len(values[2])]
            for name, values in by_revenue
        ],
    )
    write_table(
        "category_revenue.csv",
        ["Category", "TotalRevenue"],
        [
            [name, f"{revenue:.2f}"]
            for name, revenue in sorted(categories.items(), key=lambda item: (-item[1], item[0]))
        ],
    )
    write_table(
        "city_sales.csv",
        ["City", "OrderCount", "TotalRevenue"],
        [
            [name, len(values[2]), f"{values[1]:.2f}"]
            for name, values in sorted(cities.items(), key=lambda item: (-item[1][1], item[0]))
        ],
    )
    write_table(
        "monthly_revenue.csv",
        ["Month", "OrderCount", "TotalRevenue"],
        [
            [month, len(values[2]), f"{values[1]:.2f}"]
            for month, values in sorted(months.items())
        ],
    )

    print(f"Records: {len(sales)}")
    print(f"Distinct orders: {len(orders)}")
    print(f"Total revenue: ${total_revenue:.2f}")
    print(f"Average revenue per order: ${total_revenue / len(orders):.3f}")
    print("Wrote five reference tables to results/")


if __name__ == "__main__":
    main()
