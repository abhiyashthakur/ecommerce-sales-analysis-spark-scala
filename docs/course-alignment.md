# CAB304 Syllabus Alignment

This coursework project demonstrates several course concepts using small,
reproducible examples. The main sales analysis remains the central application;
the practical commands are separate learning exercises. The website is a
static storefront demo and is not connected to the Spark data.

| Syllabus area | Project evidence | Boundary |
|---|---|---|
| Spark and Scala foundations | `Main.scala`, `PracticalDemos.scala`, and `run scala-basics` demonstrate a SparkSession, local execution, Scala values, functions, collections, and control flow. | Local mode is for learning; it is not a cluster benchmark. |
| RDDs and transformations/actions | `run word-count` uses `flatMap`, `filter`, `map`, `reduceByKey`, `count`, `saveAsTextFile`, and `collect` on a small fixed text sample. | The word-count input is not the sales CSV; output is written under ignored `target/`. |
| DataFrames and Spark SQL | The sales job validates a typed CSV, aggregates product/category/city/month summaries, joins order rows to product metrics, and runs SQL over temporary views. | The supplied sales data is synthetic, with one line per order. |
| Structured Streaming | `run streaming-demo` counts synthetic rate-source events in event-time windows and records query progress in a checkpoint. | It is deliberately bounded to five seconds; it does not connect to a message broker or live business data. |
| Spark MLlib | `run mllib-demo` standardizes product units/revenue and runs K-means. | Cluster labels are exploratory and do not imply customer or product quality. |
| GraphX | `run graphx-demo` applies PageRank to a small illustrative product/category graph. | The graph is synthetic and is not a recommendation engine. |
| Ecosystem and deployment | This report and README describe Spark SQL, MLlib, GraphX, SparkR, local execution, and a generic Spark cluster submission path. | SparkR is a separate R API and is not part of this Scala build. The project is not deployed to YARN or a Spark cluster. |
| Optimization and workflows | Local shuffle partitions are configurable; the main job caches reused data and exposes Spark's local UI. `deploy/airflow_sales_dag.py` is an optional Airflow DAG template. | Airflow is not installed or scheduled by this repository. Tune settings with measurements on the target cluster. |
| Cloud integration | The existing web demo can be served separately from the Spark app; the presenter panel runs a fixed local job and keeps its backend on loopback. | Do not expose the Spark UI or describe the static cart as connected to Spark. |

## Run the practicals

From the repository root with JDK 17 and SBT installed:

```bash
sbt "run scala-basics"
sbt "run word-count"
sbt "run mllib-demo"
sbt "run graphx-demo"
sbt "run streaming-demo"
sbt "run all-demos"
```

The streaming command ends after five seconds. Its checkpoint is written under
`target/checkpoints/rate-stream-demo`, which is ignored by Git.

## Cluster deployment outline

The checked-in build uses Spark 3.5.1 and the local SBT runner. On a separately
configured Spark 3.5.1 cluster, package the Scala application and submit the
result with the cluster's Spark installation:

```bash
sbt package
spark-submit \
  --class com.example.sales.Main \
  --master yarn \
  --deploy-mode client \
  target/scala-2.12/ecommerce-sales-analysis-spark-scala_2.12-1.0.0.jar \
  sales hdfs:///path/to/sales_data.csv
```

Use the cluster manager, file system, authentication, and deploy mode approved
by the administrator. The input path must be readable by the cluster. A packaged
application is not proof of a successful cluster deployment; this example is
guidance only. Spark 3.5.1's supported cluster-manager options should be checked
against the actual Spark distribution; do not assume older Mesos instructions
apply.

## Performance and workflow notes

- The small local dataset uses four SQL shuffle partitions by default. Override
  this with `-Dspark.sql.shuffle.partitions=<count>`; larger workloads require
  measurements rather than copying the local value.
- The analysis caches the prepared sales frame and product aggregates because
  multiple actions reuse them, then unpersists them at completion.
- When diagnosing a slow query, inspect the Spark UI on loopback and use
  `DataFrame.explain("formatted")` to review the plan before changing settings.
- `deploy/airflow_sales_dag.py` is an optional Airflow 2.x DAG template that
  invokes only the fixed local sales-analysis command. This repository does
  not install Airflow or schedule a production workflow. Install it in a
  separate Airflow environment and set `SALES_ANALYSIS_PROJECT_DIR` there.
- Cloud hosting of the static website does not make the Spark application a
  distributed cloud service. Keep the demo backend and Spark UI private.

## Related ecosystem concepts

SparkR exposes Spark SQL/DataFrame functionality through R; it is a separate
language binding and is not mixed into this Scala application. Structured
Streaming is demonstrated using a built-in rate source, while the GraphX
example shows graph-parallel processing. More realistic web-traffic, IoT,
social-network, or financial workloads would require suitable data, validation,
and deployment infrastructure beyond this coursework sample.
