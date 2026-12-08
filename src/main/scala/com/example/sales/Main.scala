package com.example.sales

import org.apache.spark.sql.{DataFrame, SparkSession}
import org.apache.spark.sql.functions._
import org.apache.spark.sql.types._

import scala.util.control.NonFatal

object Main {
  private val defaultDataPath = "data/sales_data.csv"
  private val demoCommands =
    Set("sales", "word-count", "scala-basics", "streaming-demo", "mllib-demo", "graphx-demo", "all-demos", "mongo", "mongo-server")

  // Declare the CSV schema explicitly so values are validated and typed at ingestion.
  private val salesSchema: StructType = StructType(Seq(
    StructField("OrderID", StringType, nullable = false),
    StructField("OrderDate", StringType, nullable = false),
    StructField("CustomerID", StringType, nullable = false),
    StructField("ProductName", StringType, nullable = false),
    StructField("Category", StringType, nullable = false),
    StructField("Quantity", IntegerType, nullable = false),
    StructField("UnitPrice", DoubleType, nullable = false),
    StructField("Revenue", DoubleType, nullable = false),
    StructField("City", StringType, nullable = false)
  ))

  def main(args: Array[String]): Unit = {
    val command = args.headOption.filter(demoCommands.contains).getOrElse("sales")
    val dataPath = args.drop(1).headOption.getOrElse(
      args.headOption.filterNot(demoCommands.contains).getOrElse(defaultDataPath)
    )
    if (command == "mongo" || command == "mongo-server") {
      val mongoArgs = if (command == "mongo-server") Array("server") else args.drop(1)
      try MongoApp.run(mongoArgs)
      catch {
        case NonFatal(error) =>
          System.err.println(s"MongoDB task '$command' failed: ${error.getMessage}")
          throw error
      }
      return
    }

    val spark = SparkSession.builder()
      .appName("E-Commerce Sales Analysis")
      .master(sys.props.getOrElse("spark.master", "local[*]"))
      .config("spark.ui.bindAddress", sys.props.getOrElse("spark.ui.bindAddress", "127.0.0.1"))
      .config("spark.sql.shuffle.partitions", sys.props.getOrElse("spark.sql.shuffle.partitions", "4"))
      .getOrCreate()

    spark.sparkContext.setLogLevel("WARN")

    try {
      command match {
        case "scala-basics" => PracticalDemos.runScalaBasics()
        case "word-count" => PracticalDemos.runWordCount(spark)
        case "streaming-demo" => PracticalDemos.runStructuredStreaming(spark)
        case "graphx-demo" => PracticalDemos.runGraphX(spark)
        case "mllib-demo" => withSales(spark, dataPath) { (_, productSales) =>
          PracticalDemos.runMllib(spark, productSales)
        }
        case "all-demos" => withSales(spark, dataPath) { (sales, productSales) =>
          runAnalysis(spark, sales, productSales, dataPath)
          PracticalDemos.runScalaBasics()
          PracticalDemos.runWordCount(spark)
          PracticalDemos.runMllib(spark, productSales)
          PracticalDemos.runGraphX(spark)
          PracticalDemos.runStructuredStreaming(spark)
        }
        case _ => withSales(spark, dataPath) { (sales, productSales) =>
          runAnalysis(spark, sales, productSales, dataPath)
        }
      }
    } catch {
      case NonFatal(error) =>
        System.err.println(s"Spark demo '$command' failed: ${error.getMessage}")
        throw error
    } finally {
      spark.stop()
    }
  }

  private def withSales(spark: SparkSession, dataPath: String)(run: (DataFrame, DataFrame) => Unit): Unit = {
    val sales = readSales(spark, dataPath).cache()
    val rowCount = sales.count()
    require(rowCount > 0, s"No valid sales rows were found in '$dataPath'.")
    val productSales = sales.groupBy("ProductName")
      .agg(
        sum(col("Quantity")).as("UnitsSold"),
        sum(col("Revenue")).as("ProductRevenue"),
        countDistinct(col("OrderID")).as("OrderCount")
      )
      .cache()

    try run(sales, productSales)
    finally {
      productSales.unpersist()
      sales.unpersist()
    }
  }

  private def readSales(spark: SparkSession, dataPath: String): DataFrame = {
    // Read the headered CSV and parse dates into Spark's DateType for time analysis.
    val rawSales = spark.read
      .schema(salesSchema)
      .option("header", "true")
      .option("mode", "FAILFAST")
      .csv(dataPath)

    val sales = rawSales
      .withColumn("OrderDate", to_date(col("OrderDate"), "yyyy-MM-dd"))
      .filter(
        col("OrderID").isNotNull &&
          col("OrderDate").isNotNull &&
          col("Quantity") > 0 &&
          col("UnitPrice") >= 0 &&
          col("Revenue") >= 0
      )
    sales
  }

  private def runAnalysis(
    spark: SparkSession,
    sales: DataFrame,
    productSales: DataFrame,
    dataPath: String
  ): Unit = {
    val rowCount = sales.count()
    println(s"\nLoaded $rowCount valid order records from: $dataPath")

    // Basic inspection: schema and a small sample are useful first actions in Spark.
    println("\n=== DataFrame schema ===")
    sales.printSchema()
    println("\n=== Sample records ===")
    sales.show(10, truncate = false)

    // Aggregations use DataFrame transformations; actions below trigger their execution.
    val totals = sales.agg(
      sum(col("Revenue")).as("TotalRevenue"),
      countDistinct(col("OrderID")).as("TotalOrders"),
      avg(col("Revenue")).as("AverageRevenuePerOrder")
    ).first()

    println(f"\nTotal revenue: $$${totals.getAs[Double]("TotalRevenue")}%.2f")
    println(s"Total orders: ${totals.getAs[Long]("TotalOrders")}")
    println(f"Average revenue per order: $$${totals.getAs[Double]("AverageRevenuePerOrder")}%.2f")

    println("\n=== Top 10 selling products (by units sold) ===")
    productSales.orderBy(desc("UnitsSold"), asc("ProductName")).show(10, truncate = false)

    println("\n=== Highest revenue-generating product ===")
    productSales.orderBy(desc("ProductRevenue"), asc("ProductName")).show(1, truncate = false)

    println("\n=== Category-wise revenue ===")
    val categoryRevenue = sales.groupBy("Category")
      .agg(sum(col("Revenue")).as("TotalRevenue"))
      .orderBy(desc("TotalRevenue"))
    categoryRevenue.show(truncate = false)

    println("\n=== Top 5 categories by revenue ===")
    categoryRevenue.limit(5).show(truncate = false)

    println("\n=== City-wise sales ===")
    val citySales = sales.groupBy("City")
      .agg(
        sum(col("Revenue")).as("TotalRevenue"),
        countDistinct(col("OrderID")).as("OrderCount")
      )
      .orderBy(desc("TotalRevenue"))
    citySales.show(truncate = false)

    // Join order-level rows to product-level metrics with both Spark APIs.
    val productMetrics = productSales.select("ProductName", "UnitsSold", "ProductRevenue")
    println("\n=== Orders enriched with product metrics (DataFrame join) ===")
    sales.join(productMetrics, Seq("ProductName"), "inner")
      .select("OrderID", "ProductName", "Category", "Revenue", "UnitsSold", "ProductRevenue")
      .show(5, truncate = false)

    // Register temporary views to demonstrate a SQL join and monthly aggregation.
    sales.createOrReplaceTempView("sales")
    productSales.createOrReplaceTempView("product_performance")
    println("\n=== Product metrics joined in Spark SQL ===")
    spark.sql(
      """
        |SELECT s.OrderID, s.ProductName, s.Revenue,
        |       p.UnitsSold, p.ProductRevenue
        |FROM sales s
        |INNER JOIN product_performance p
        |  ON s.ProductName = p.ProductName
        |ORDER BY s.OrderID
        |LIMIT 5
        |""".stripMargin
    ).show(truncate = false)

    println("\n=== Monthly sales trend (Spark SQL) ===")
    val monthlySales = spark.sql(
      """
        |SELECT date_format(OrderDate, 'yyyy-MM') AS Month,
        |       SUM(Revenue) AS TotalRevenue,
        |       COUNT(DISTINCT OrderID) AS OrderCount
        |FROM sales
        |GROUP BY date_format(OrderDate, 'yyyy-MM')
        |ORDER BY Month
        |""".stripMargin
    )
    monthlySales.show(24, truncate = false)

    println("\n=== Product sales performance (revenue descending) ===")
    productSales.orderBy(desc("ProductRevenue"), asc("ProductName")).show(15, truncate = false)
  }
}
