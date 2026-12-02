# 12-Slide Presentation: 5–7 Minutes

Suggested pace: approximately 30 seconds per slide, with a little extra time
for the results. Use the screenshot-friendly CSV tables in `results/` for the
results slide. All numbers are computed from the synthetic included dataset.

## Slide 1 — Title (15 seconds)

**E-Commerce Sales Analysis using Apache Spark and Scala**<br>
BCA (Data Science) | CA-3<br>
[Student name] · [Roll number] · [College]

**Speaker note:** I will demonstrate how Spark and Scala turn order records
into product, category, city, and monthly sales insights.

## Slide 2 — Introduction (25 seconds)

- E-commerce order records reveal what sells and where revenue comes from.
- This project analyzes 300 fictional order records from 2024.
- Apache Spark DataFrames and Spark SQL perform the analysis.

**Speaker note:** The project is a small local demonstration of techniques
that also apply to larger distributed datasets.

## Slide 3 — Problem Statement (25 seconds)

- Manually summarizing transaction rows is slow and error-prone.
- Businesses need repeatable answers by product, category, location, and month.
- The goal is to create a clear, reproducible analytics pipeline.

**Speaker note:** The project converts a CSV into useful, sortable measures.

## Slide 4 — Objectives (25 seconds)

- Load the CSV with a defined schema and inspect records.
- Calculate revenue, distinct orders, and average order revenue.
- Rank products and summarize categories, cities, and monthly sales.
- Explain Spark transformations, actions, and SQL.

## Slide 5 — Technology Stack (25 seconds)

- **Apache Spark 3.5.1** — local distributed data processing engine
- **Spark SQL / DataFrames** — structured transformations and aggregations
- **Scala 2.12.18** — JVM language used for the application
- **SBT 1.9.9** — dependency management and build
- **IntelliJ IDEA** — optional SBT project import and editing

## Slide 6 — Dataset Overview (30 seconds)

- 300 order lines · 300 unique orders · 12 months in 2024
- 15 products · 5 categories · 10 Indian cities
- Columns: order/date/customer/product/category/quantity/price/revenue/city
- Synthetic, deterministic data; line revenue = quantity × unit price

**Speaker note:** This teaching sample has one line per order, a simplifying
assumption that is called out in the report.

## Slide 7 — Architecture (30 seconds)

**CSV Dataset → Spark Session → DataFrame Processing → Aggregation & Analysis
→ Reports and Insights**

Place `docs/architecture.svg` on this slide.

**Speaker note:** The application reads and types the CSV, transforms the
DataFrame, calculates grouped measures, and presents tables.

## Slide 8 — Methodology (30 seconds)

1. Read headered CSV using an explicit schema.
2. Parse dates, filter invalid rows, cache prepared data.
3. Group and aggregate by product, category, city, and month.
4. Sort results and display concise tables.

**Speaker note:** `groupBy` and `agg` are transformations; `show`, `count`,
and `first` are actions that trigger Spark execution.

## Slide 9 — Code Highlights (35 seconds)

```scala
val productSales = sales.groupBy("ProductName")
  .agg(
    sum("Quantity").as("UnitsSold"),
    sum("Revenue").as("ProductRevenue")
  )

sales.createOrReplaceTempView("sales")
spark.sql("SELECT ... FROM sales GROUP BY ...")
```

**Speaker note:** The DataFrame API handles the product ranking; a temporary
view allows the monthly trend to be expressed in SQL. The source has the full
queries and schema.

## Slide 10 — Analysis Results (45 seconds)

| Measure | Result |
|---|---:|
| Total revenue | $23,632.50 |
| Orders | 300 |
| Average revenue/order | $78.78 |
| Highest-revenue product | Running Shoes — $3,996.00 |
| Top category | Electronics — $8,983.10 |
| Top city | Ahmedabad — $3,904.22 |
| Highest month | Oct 2024 — $2,625.19 |

**Speaker note:** The unit-sales leader is Wireless Mouse (55 units), whereas
Running Shoes leads revenue. Use the top-product and monthly CSV tables for
legible screenshots.

## Slide 11 — Conclusion (25 seconds)

- The Spark pipeline produces repeatable summaries from raw CSV.
- DataFrames and SQL answer complementary business questions.
- The results are descriptive and apply only to the generated sample.
- Future improvements: multi-line orders, charts, Parquet, and forecasting.

## Slide 12 — Thank You (10 seconds)

**Thank You**<br>
Questions?

**Speaker note:** I welcome your questions about the data, Spark workflow, or
the results.
