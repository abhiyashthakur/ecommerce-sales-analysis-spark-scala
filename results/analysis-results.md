# Example Analysis Results

These values and tables are derived from the bundled, synthetic 2024 CSV.
Run `python3 scripts/export_reference_results.py` to regenerate the
screenshot-friendly CSV tables. Running `sbt run` calculates the equivalent
metrics in Spark and prints the full tables to the console.

## Overall metrics

| Metric | Result |
|---|---:|
| Valid data rows | 300 |
| Distinct orders | 300 |
| Total revenue | $23,632.50 |
| Average revenue per order | $78.78 |
| Highest-revenue product | Running Shoes ($3,996.00) |
| Highest-revenue category | Electronics ($8,983.10) |
| Highest-revenue city | Ahmedabad ($3,904.22) |
| Highest-revenue month | 2024-10 ($2,625.19) |

The unrounded average is $78.775. Tables can be opened in a spreadsheet,
copied into a report, or used as clean screenshot assets.

## Top 10 products by units sold

| Product | Units | Revenue |
|---|---:|---:|
| Wireless Mouse | 55 | $1,374.45 |
| Running Shoes | 54 | $3,996.00 |
| Denim Jeans | 52 | $2,574.00 |
| Desk Lamp | 50 | $1,749.50 |
| USB-C Charger | 48 | $959.52 |
| Bluetooth Headphones | 47 | $3,289.53 |
| Data Science Handbook | 42 | $1,890.00 |
| Stainless Water Bottle | 41 | $1,025.00 |
| Cotton T-Shirt | 39 | $721.50 |
| Resistance Bands | 36 | $611.64 |

## Category revenue

| Category | Revenue |
|---|---:|
| Electronics | $8,983.10 |
| Clothing | $7,291.50 |
| Home & Kitchen | $3,368.50 |
| Books | $2,658.00 |
| Sports | $1,331.40 |

## City sales

| City | Orders | Revenue |
|---|---:|---:|
| Ahmedabad | 44 | $3,904.22 |
| Delhi | 37 | $3,337.14 |
| Jaipur | 27 | $2,599.69 |
| Pune | 31 | $2,200.19 |
| Chennai | 30 | $2,175.15 |
| Kolkata | 30 | $2,032.78 |
| Bengaluru | 24 | $2,011.58 |
| Mumbai | 21 | $1,936.73 |
| Hyderabad | 30 | $1,916.22 |
| Lucknow | 26 | $1,518.80 |

## Monthly revenue

| Month | Orders | Revenue |
|---|---:|---:|
| 2024-01 | 25 | $1,628.22 |
| 2024-02 | 25 | $2,053.32 |
| 2024-03 | 25 | $1,754.73 |
| 2024-04 | 25 | $1,998.80 |
| 2024-05 | 25 | $1,750.17 |
| 2024-06 | 25 | $1,949.77 |
| 2024-07 | 25 | $1,807.72 |
| 2024-08 | 25 | $1,545.76 |
| 2024-09 | 25 | $2,104.74 |
| 2024-10 | 25 | $2,625.19 |
| 2024-11 | 25 | $2,050.30 |
| 2024-12 | 25 | $2,363.78 |

The application shows product rankings by revenue as a separate output. The
leader by product revenue is Running Shoes, while Wireless Mouse leads by
units sold.
