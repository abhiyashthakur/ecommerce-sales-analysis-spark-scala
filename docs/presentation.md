# 13-Slide Presentation: 5–7 Minutes

Suggested pace: approximately 25–30 seconds per slide, with extra time for
results and practical demonstrations. All sales figures are computed from the
synthetic included dataset. Make clear that the website, dataset, and optional
Spark practicals are separate parts of the coursework demo.

## Slide 1 — Title (15 seconds)

**E-Commerce Sales Analysis using Apache Spark and Scala**<br>
BCA (Data Science) | CA-3<br>
3rd Semester · Lovely Professional University<br>
Abhiyash Thakur (38) · Aryan (23) · BCA commenced 2025

**Speaker note:** This coursework combines a fictional storefront with a
separate set of Apache Spark and Scala learning exercises.

## Slide 2 — Introduction (25 seconds)

- E-commerce order records reveal what sells and where revenue comes from.
- This project analyzes 300 fictional order records from 2024.
- Apache Spark DataFrames and Spark SQL perform the sales analysis.
- Separate commands demonstrate RDDs, streaming, MLlib, and GraphX.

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
- **Spark MLlib** — product-metric clustering practical
- **GraphX** — small graph PageRank practical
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

**CSV → Spark Session → DataFrame + SQL sales analysis → Results**

Separate practicals use RDD word count, a synthetic rate stream, MLlib K-means,
and GraphX PageRank.

Place `docs/architecture.svg` on this slide.

**Speaker note:** The SVG shows the primary batch workflow. The other practicals
are separate entry points; the static storefront and its browser-local cart do
not feed the Spark analysis.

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
spark.sql("SELECT ... FROM sales s JOIN product_performance p ...")

lines.flatMap(_.split("\\W+"))
  .map(word => (word, 1))
  .reduceByKey(_ + _)
  .saveAsTextFile("target/word-count-...")
```

**Speaker note:** The DataFrame API handles the product ranking; a temporary
view supports monthly aggregation and a join. The RDD example shows
transformations and count/save/collect actions on a separate, fixed text sample.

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

## Slide 11 — Beyond the sales table (35 seconds)

- **RDD:** word count with `flatMap`, `filter`, `map`, `reduceByKey`, `count`,
  `saveAsTextFile`, and `collect`.
- **Structured Streaming:** five-second synthetic rate-source window demo with
  checkpointing.
- **MLlib:** K-means on standardized product units and revenue.
- **GraphX:** PageRank on a toy product/category graph.

**Speaker note:** These are bounded educational examples, not live systems or
business recommendations. Cluster deployment and Airflow scheduling are
documented options, not deployed services.

## Slide 12 — Conclusion and limitations (25 seconds)

- The sales pipeline produces repeatable summaries from a synthetic CSV.
- DataFrames, SQL, RDDs, streaming, MLlib, and GraphX show different Spark APIs.
- The main analysis runs locally; cluster deployment is documented but untested.
- The storefront cart is browser-local and never supplies data to Spark.
- Future improvements: multi-line orders, real streaming input, charts, and
  tested cluster deployment.

## Slide 13 — Thank You (10 seconds)

**Thank You**<br>
Questions?

**Speaker note:** I welcome your questions about the data, Spark workflow, or
the results. The project was completed collaboratively by Abhiyash Thakur and
Aryan.
