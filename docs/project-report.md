# E-Commerce Sales Analysis using Apache Spark and Scala

## 1. Cover Page

**Project title:** E-Commerce Sales Analysis using Apache Spark and Scala<br>
**Course:** BCA (Data Science)<br>
**Assessment:** CA-3 Project<br>
**Submitted by:** Abhiyash Thakur and Aryan<br>
**Roll numbers:** 38 and 23<br>
**Semester:** 3rd Semester<br>
**Submitted to:** Shakshi Garg<br>
**Institution:** Lovely Professional University (LPU)<br>
**Academic year:** 2025 (BCA commencement year)

## 2. Certificate

This is to certify that **Abhiyash Thakur**, roll number **38**, and **Aryan**,
roll number **23**, have completed the project titled **“E-Commerce Sales
Analysis using Apache Spark and Scala”** as part of the BCA (Data Science)
CA-3 assessment for the academic year beginning in **2025**. The work is
submitted for academic evaluation under my guidance.

**Project guide:** ____________________<br>
**Head of department:** ____________________<br>
**Date:** ____________________<br>
**Institution seal:** ____________________

*Replace the placeholders and obtain signatures from the appropriate faculty.
This template is not an issued institutional certificate.*

## 3. Acknowledgement

We would like to thank **Shakshi Garg**, to whom this project is submitted,
and Lovely Professional University. We also acknowledge the Apache Spark and
Scala documentation and the authors of the referenced learning materials,
which helped us understand distributed data processing and functional
programming. The dataset used here is synthetic and was created for this
educational demonstration.

## 4. Abstract

This project demonstrates how Apache Spark and Scala can be used to analyze
transaction-style e-commerce data. A 300-row, fictional CSV dataset is loaded
into a Spark DataFrame using an explicit schema. The application inspects the
data, validates and parses dates, and uses DataFrame transformations and Spark
SQL aggregations to calculate revenue, order counts, product rankings,
category and city performance, average revenue per order, and monthly trends.
Separate practical commands demonstrate Scala fundamentals, RDD word count,
DataFrame and SQL joins, a bounded Structured Streaming query, MLlib K-means,
and GraphX PageRank.
The checked-in example data produces total revenue of **$23,632.50** across
**300 orders**, with **Running Shoes** as the highest-revenue product and
**Electronics** as the top-revenue category. The project is designed to be
small enough to explain in a classroom presentation while illustrating Spark
concepts from low-level RDD operations through structured and graph processing.
All examples are local, synthetic, and educational rather than production claims.

## 5. Introduction

E-commerce systems generate transaction records that can be used to understand
product demand, regional performance, and changes over time. This project
models a basic analytics workflow: load structured order data, inspect and
prepare it, aggregate it by useful business dimensions, and communicate the
results as tables and findings.

Apache Spark is a distributed data-processing engine. Spark SQL provides
relational operations, and its DataFrame API allows an analyst to express
transformations as a query plan. Scala is a statically typed language that runs
on the Java Virtual Machine and is commonly used with Spark. The checked-in
examples run locally for teaching purposes; cluster submission is documented
separately and has not been tested against a live cluster.

## 6. Problem Statement

Raw sales rows are difficult to summarize manually, and the same questions
often need to be asked across several dimensions. The project addresses how to
load order records reliably and calculate repeatable measures of sales
performance, including the products, categories, cities, and months that
contribute most to revenue or units sold.

## 7. Objectives

1. Load a headered CSV file into a Spark DataFrame with an explicit schema.
2. Display the schema and sample records for inspection.
3. Calculate total revenue, distinct orders, and average revenue per order.
4. Rank products by units sold and by revenue.
5. Summarize revenue by category and city.
6. Use Spark SQL to calculate a chronological monthly sales trend.
7. Demonstrate RDD transformations/actions, Scala fundamentals, and joins.
8. Introduce Structured Streaming, checkpointing, MLlib clustering, and GraphX.
9. Document optimization, cluster deployment, cloud-safety, and workflow options.
10. Provide reproducible code, data, documentation, and example tables.

## 8. Scope

The core analysis covers 300 fictional order lines from January through
December 2024, 15 products, five categories, and ten Indian cities. Each row
represents one product line and each sample order has exactly one line. The
sales analysis runs in local Spark mode. Additional isolated practicals use
fixed text, an in-memory toy graph, product aggregates, and Spark's synthetic
rate source; the streaming demonstration runs for five seconds and stops.
Nothing in this project is a production checkout, inventory, customer
profiling, financial forecast, or live streaming service.

## 9. Literature Review

The Apache Spark project describes Spark as a unified engine for large-scale
data analytics and documents Spark SQL as the module for structured data
processing. Its DataFrame API offers named columns and query optimization
through Spark SQL's execution engine. The Spark programming guide explains
that transformations build a logical computation and actions request results,
which is the basis of Spark's lazy evaluation model.

The Scala language documentation introduces Scala's JVM execution, static
typing, and functional programming features. These characteristics support
concise expression of data transformations while retaining compile-time type
checking for much of the application. The SBT documentation describes the
standard build definition used here to pin the Scala and Spark dependencies.

This project applies these established concepts to a small, transparent
example rather than claiming a new distributed algorithm. The references are
listed in Section 20.

## 10. System Architecture

The main batch data path is:

**CSV Dataset → Spark Session → DataFrame Processing → Aggregation & Analysis
→ Reports and Insights**

The driver creates a SparkSession and reads the CSV with a declared schema.
Spark builds query plans for transformations such as date parsing, filtering,
grouping, aggregation, and sorting. Actions such as `count`, `show`, and
`first` execute those plans. The results are displayed as console tables and
documented in the included report and presentation material. Independent
practicals reuse the same SparkSession to demonstrate RDDs, MLlib, GraphX, and
Structured Streaming. The website is a separate static storefront; its sample
products and browser-local cart do not flow into Spark.

An editable Mermaid source and a standalone SVG diagram are in `docs/`.

## 11. Methodology

1. **Prepare the data:** Generate a deterministic synthetic CSV with a fixed
   random seed, one order line per order, product/category values, dates,
   quantities, unit prices, revenue, and city.
2. **Create the Spark application:** Build a SparkSession in local mode and
   define the expected input columns and data types.
3. **Ingest and prepare:** Read the headered CSV in fail-fast mode, parse
   `OrderDate` to a date, filter invalid required values, and cache the
   prepared DataFrame for repeated analyses.
4. **Inspect:** Print the schema and ten sample rows.
5. **Analyze:** Apply DataFrame `groupBy`, `agg`, `sum`, `avg`, `countDistinct`,
   `orderBy`, `limit`, and joins; register temporary views and issue SQL for
   joined product metrics and the monthly trend.
6. **Practice RDD operations:** Count words in a fixed text sample using
   `flatMap`, `filter`, `map`, `reduceByKey`, `count`, `saveAsTextFile`, and
   `collect`.
7. **Explore other Spark modules:** Run a bounded event-time stream with a
   checkpoint, cluster product metrics with MLlib K-means, and rank a toy
   directed graph with GraphX.
8. **Present:** Show the analysis tables and use the checked-in result exports
   as screenshot-friendly tables in the report or slides.

`groupBy`, `agg`, filtering, sorting, and column expressions are
transformations. They are generally evaluated lazily. `count`, `first`, and
`show` are actions that cause Spark to execute the required plans.

## 12. Dataset Description

The file is `data/sales_data.csv`; it contains 300 data rows plus a header.
All records are fictional and generated with `scripts/generate_dataset.py`.
There are no blank values in the generated file. Dates use ISO `yyyy-MM-dd`;
prices and revenue are decimal currency amounts recorded to two places.

| Column | Type used by application | Description |
|---|---|---|
| `OrderID` | String | Unique order identifier |
| `OrderDate` | Date after parsing | Order date in ISO format |
| `CustomerID` | String | Synthetic customer identifier |
| `ProductName` | String | Product on the order line |
| `Category` | String | Product category |
| `Quantity` | Integer | Number of units |
| `UnitPrice` | Double | Price per unit |
| `Revenue` | Double | Line revenue (`Quantity × UnitPrice`) |
| `City` | String | Customer/order city |

The source CSV stores `OrderDate` as text; the application parses it to Spark
`DateType`. `Revenue` is treated as a floating-point numeric measure for this
educational sample. A financial production system should use a decimal type
with explicit precision and rounding rules.

## 13. Implementation

The batch implementation is in
`src/main/scala/com/example/sales/Main.scala`; the practical examples are in
`src/main/scala/com/example/sales/PracticalDemos.scala`. Their main stages are:

- **Session and schema:** A SparkSession is created with local execution as the
  default. A `StructType` declares the CSV fields.
- **Read and prepare:** The CSV reader uses `header=true` and `FAILFAST`. The
  date is parsed, invalid values are filtered, and the result is cached.
- **Overall measures:** One aggregation computes revenue sum, distinct order
  count, and average revenue per row/order.
- **Product measures:** Grouping by product calculates units sold, revenue,
  and distinct orders, supporting rankings by both quantity and revenue.
- **Join examples:** Join order rows to the grouped product metrics through the
  DataFrame API and through a Spark SQL query.
- **Category and city measures:** Grouped summaries are ordered from highest
  to lowest revenue.
- **Monthly measure:** A temporary view named `sales` is queried with Spark
  SQL to group revenue by `yyyy-MM`.
- **RDD practical:** A fixed three-line sample demonstrates RDD
  `flatMap`/`filter`/`map`/`reduceByKey` transformations and `count`,
  `saveAsTextFile`, and `collect` actions. Output is written to a unique
  ignored directory under `target/`.
- **Structured Streaming:** Spark's `rate` source feeds five-second event-time
  windows. The console sink uses a checkpoint under `target/` and the query is
  stopped after five seconds so a class demonstration cannot run indefinitely.
- **MLlib and GraphX:** K-means segments standardized product metrics; PageRank
  runs on a small synthetic graph of a shop, categories, and products.
- **Cleanup and errors:** Non-fatal failures are reported with the selected
  demo command and propagated; `spark.stop()` executes in `finally`.

Run the batch analysis with `sbt run`, or use the commands in the README and
`docs/course-alignment.md` for each practical. The first run downloads
dependencies. JDK 17 is recommended for the pinned Spark version.

## 14. Source Code Explanation

The application entry point is `Main.main`. With no arguments it analyzes
`data/sales_data.csv`; a command argument selects an individual practical or
`all-demos`. The SparkSession is the entry point for DataFrame and SQL
functionality. The explicit `salesSchema` avoids relying on schema inference
and documents the expected types.

`rawSales.withColumn` creates a parsed date expression. The subsequent
`filter` retains rows with usable identifiers and date, positive quantity,
and nonnegative price and revenue. `cache` is an optimization for the
repeated actions in this small workflow, not a requirement for correctness.

`groupBy(...).agg(...)` expresses the business summaries. `orderBy` and
`limit` generate ranked subsets. A join enriches each order with product-level
metrics, and `createOrReplaceTempView` makes those frames available to SQL.
The RDD practical uses transformations to build word counts and actions to
count, save, and retrieve the small result. The streaming practical is an
independent rate-source query. Spark transformations describe work; actions
execute it.

## 15. Results and Outputs

The bundled CSV produces the following key values:

- **Total revenue:** $23,632.50
- **Distinct orders:** 300
- **Average revenue per order:** $78.78 (the unrounded mean is $78.775)
- **Top revenue product:** Running Shoes, $3,996.00
- **Top category:** Electronics, $8,983.10
- **Top city:** Ahmedabad, $3,904.22
- **Highest month:** October 2024, $2,625.19

“Top-selling product” means most units sold, while “highest-revenue product”
means the greatest sum of `Revenue`; these rankings are not interchangeable.
The product and city rankings, category totals, and complete monthly trend are
in `results/analysis-results.md` and the adjacent CSV files. The app prints
equivalent analysis tables when run. The separate MLlib, GraphX, and streaming
examples are exploratory teaching outputs and are not included in the headline
sales metrics.

## 16. Advantages

- Uses a clear, repeatable pipeline rather than manual spreadsheet counting.
- Demonstrates both DataFrame expressions and Spark SQL.
- Compares RDD transformations/actions with higher-level DataFrame operations.
- Provides bounded introductions to Structured Streaming, MLlib, and GraphX.
- Uses explicit schema and input validation, making assumptions visible.
- Includes a documented, untested cluster-submission outline.
- The deterministic data generator makes classroom demonstrations repeatable.
- Ranking by units and revenue provides two distinct views of product success.

## 17. Limitations

- The dataset is small and synthetic; local execution does not demonstrate
  cluster-scale performance.
- The streaming source is Spark's generated rate source and runs only for a
  short demonstration window; it does not prove message-broker integration,
  late-event handling, or production recovery.
- The K-means and PageRank practicals use small artificial inputs and make no
  predictive or recommendation-quality claims.
- Each order contains one product line, so order count equals row count and
  average row revenue equals average order revenue in this sample.
- The data does not model returns, discounts, tax, shipping, currencies,
  inventory, or missing/late-arriving events.
- Floating-point fields are used for educational simplicity rather than
  financial-grade decimal arithmetic.
- The analysis is descriptive and does not establish causes or forecast demand.
- Results reflect one generated year and should not be generalized to a real
  retailer.

## 18. Future Scope

The project could be extended with multi-line orders, discount and return
handling, decimal currency types, data-quality reports, Parquet output, charts,
dashboard integration, a real message broker, automated recovery tests,
production Airflow scheduling, and execution on a managed Spark cluster. With
suitable real data and governance, further work could include customer cohorts,
product-level seasonality, and forecasting.

## 19. Conclusion

Abhiyash Thakur and Aryan completed a reproducible coursework project that
demonstrates Spark with Scala across schema-validated CSV ingestion,
DataFrame/SQL joins, RDD word count, bounded Structured Streaming, MLlib
clustering, and GraphX PageRank. The included synthetic dataset yields
$23,632.50 in revenue across 300 orders; Electronics leads category revenue,
Running Shoes leads product revenue, and Wireless Mouse leads units sold.
The project meets its learning objectives with runnable local demonstrations
and transparent documentation. Cluster deployment and production-grade
streaming remain future work, not claimed results. All figures are generated
examples and are not real business claims.

## 20. References

1. Apache Spark, **Spark SQL, DataFrames and Datasets Guide**,
   https://spark.apache.org/docs/3.5.1/sql-programming-guide.html
2. Apache Spark, **RDD Programming Guide**,
   https://spark.apache.org/docs/3.5.1/rdd-programming-guide.html
3. Apache Spark, **Submitting Applications**,
   https://spark.apache.org/docs/3.5.1/submitting-applications.html
4. Apache Spark, **Structured Streaming Programming Guide**,
   https://spark.apache.org/docs/3.5.1/structured-streaming-programming-guide.html
5. Apache Spark, **MLlib Guide**,
   https://spark.apache.org/docs/3.5.1/ml-guide.html
6. Apache Spark, **GraphX Programming Guide**,
   https://spark.apache.org/docs/3.5.1/graphx-programming-guide.html
7. Scala, **Scala 2 Documentation**, https://docs.scala-lang.org/
8. Scala, **Scala 2.12 API**, https://www.scala-lang.org/api/2.12.18/
9. sbt, **sbt Reference Manual**, https://www.scala-sbt.org/1.x/docs/
10. Apache Airflow, **BashOperator**,
    https://airflow.apache.org/docs/apache-airflow/stable/howto/operator/bash.html

**Accessed:** [Add the date on which you consult these online references.]
