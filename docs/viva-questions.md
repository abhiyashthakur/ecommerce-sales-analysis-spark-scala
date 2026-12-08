# Viva Preparation: 33 Questions and Answers

### 1. What is Scala?
Scala is a statically typed programming language that runs on the Java Virtual
Machine. It combines object-oriented and functional programming features.

### 2. Why was Scala used in this project?
Spark has a native Scala API, and Scala lets the project express DataFrame and
Spark SQL operations concisely while compiling against the Spark libraries.

### 3. What is Apache Spark?
Apache Spark is an engine for distributed data processing. It supports
structured and unstructured workloads and can execute locally or across a
cluster.

### 4. What is a SparkSession?
`SparkSession` is the main entry point for working with Spark SQL, DataFrames,
and SQL queries in a Spark application.

### 5. What is a DataFrame?
A DataFrame is a distributed collection of data organized into named columns,
similar to a relational table. Spark can optimize operations on it.

### 6. What is Spark SQL?
Spark SQL is Spark's module for structured data processing. It allows queries
through SQL and through DataFrame APIs.

### 7. What is an RDD?
An RDD (Resilient Distributed Dataset) is Spark's lower-level distributed
collection abstraction. It is fault-tolerant and supports parallel operations.

### 8. How is a DataFrame different from an RDD?
A DataFrame has named columns and schema information, allowing Spark SQL to
optimize relational operations. An RDD exposes lower-level objects and
transformations without the same structured query optimization.

### 9. What is a transformation?
A transformation creates a new RDD/DataFrame or a logical step in its
computation, for example `filter`, `withColumn`, `groupBy`, or `orderBy`.

### 10. What is an action?
An action requests a result or output and triggers computation, for example
`count`, `show`, `collect`, or `first`.

### 11. What is lazy evaluation?
Spark generally records transformations as a plan instead of immediately
computing each intermediate result. An action causes the required plan to run.

### 12. What is `groupBy()` used for here?
It groups order rows by a dimension such as product, category, or city so
aggregates can be calculated for each group.

### 13. What does `agg()` do?
`agg()` applies one or more aggregate expressions, such as sums and averages,
to a grouped DataFrame or the whole DataFrame.

### 14. How is total revenue calculated?
The application applies `sum("Revenue")` across all valid rows. For the
included sample the result is $23,632.50.

### 15. How is the number of orders calculated?
It uses `countDistinct("OrderID")`, so repeated order IDs would not be counted
as separate orders.

### 16. Why is the CSV schema defined explicitly?
It states the expected types, avoids the overhead and ambiguity of inference,
and makes the input contract easier to review.

### 17. How is Spark SQL used?
The DataFrame is registered as a temporary view named `sales`; an SQL query
groups revenue and distinct orders by formatted month.

### 18. What is a temporary view?
A temporary view gives a DataFrame a SQL-visible name for the lifetime of the
SparkSession. It does not create a permanent table.

### 19. What is `orderBy()` used for?
It sorts rows by one or more columns. The project uses descending totals to
show the leading products, categories, and cities.

### 20. What is the difference between units sold and product revenue?
Units sold is the sum of `Quantity`; product revenue is the sum of `Revenue`.
A low-priced high-volume item can lead units while a higher-priced product
leads revenue.

### 21. What is the difference between `count()` and `countDistinct()`?
`count()` counts rows or non-null values depending on the expression;
`countDistinct()` counts unique values. The project uses the latter for order
IDs.

### 22. What does `cache()` do?
It asks Spark to retain a DataFrame's computed partitions for reuse. It can
reduce repeated work; it is not required for correctness and should be used
when reuse justifies its memory cost.

### 23. What are driver and executors?
The driver coordinates a Spark application and plans jobs. Executors perform
tasks and store data for that application. In local mode, execution runs on
the same machine.

### 24. What are this project's main results?
The generated sample contains 300 orders and $23,632.50 revenue. Electronics
is the top category by revenue, Running Shoes is the top product by revenue,
and Wireless Mouse leads by units sold.

### 25. What are the main limitations and next steps?
The data is synthetic, small, and has one line per order. The streaming,
MLlib, and GraphX examples are also deliberately small. A realistic next
version could add multiple order lines, discounts, returns, decimal currency
types, production streaming sources, visualizations, and tested cluster
deployment.

### 26. What is the RDD word-count example demonstrating?
It parallelizes a small text sample, splits lines into words with `flatMap`,
filters empty tokens, maps each word to a count, combines counts with
`reduceByKey`, and demonstrates the `count`, `saveAsTextFile`, and `collect`
actions. The output is stored under the ignored `target/` directory.

### 27. What is the purpose of the DataFrame and SQL joins?
They join order-level records to aggregated product metrics using
`ProductName`. This demonstrates combining differently-grained tables; it
does not join the storefront cart to the analysis.

### 28. How does the Structured Streaming practical use checkpointing?
It reads Spark's synthetic `rate` source, counts events in five-second
event-time windows, and writes streaming progress/state to a checkpoint
directory. The example is bounded and stops after five seconds; it does not
demonstrate a continuously running production service.

### 29. What does the MLlib K-means example tell us?
It groups products based on standardized units-sold and revenue features.
Cluster IDs are arbitrary labels, so they should not be interpreted as
business-defined categories or a predictive result.

### 30. What does the GraphX example calculate?
It runs PageRank on a small directed graph containing a fictional shop,
categories, and products. It demonstrates graph processing APIs only; it is
not a recommendation engine.

### 31. Is the application deployed on a Spark cluster?
No. The runnable project defaults to local Spark mode. The report includes a
generic `spark-submit` outline for a separately configured cluster, but the
project has not been tested on YARN or another cluster manager.

### 32. Is the website connected to the Spark analysis?
No. The website is a static fictional storefront, and its sample products and
browser-local demo bag are separate from `data/sales_data.csv`. The checkout
does not accept payment or send cart data to Spark.

### 33. Why aren't SparkR and Airflow part of the Scala build?
SparkR is a separate API for R, while this application is written in Scala.
Airflow is a separate workflow scheduler; it is discussed as an orchestration
option but is not installed or configured in this repository.
