package com.example.sales

import org.apache.spark.sql.{DataFrame, SparkSession}
import org.apache.spark.sql.functions._
import org.apache.spark.sql.types._

import scala.util.control.NonFatal

object Main {
  private val defaultDataPath = "data/sales_data.csv"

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
    val dataPath = args.headOption.getOrElse(defaultDataPath)
    val spark = SparkSession.builder()
      .appName("E-Commerce Sales Analysis")
      .master(sys.props.getOrElse("spark.master", "local[*]"))
      .config("spark.ui.bindAddress", sys.props.getOrElse("spark.ui.bindAddress", "127.0.0.1"))
      .getOrCreate()

    spark.sparkContext.setLogLevel("WARN")

    try {
      runAnalysis(spark, dataPath)
    } catch {
      case NonFatal(error) =>
        System.err.println(s"Sales analysis failed for '$dataPath': ${error.getMessage}")
        throw error
    } finally {
      spark.stop()
    }
  }

  private def runAnalysis(spark: SparkSession, dataPath: String): Unit = {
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
      .cache()

    val rowCount = sales.count()
    require(rowCount > 0, s"No valid sales rows were found in '$dataPath'.")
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

    // Grouped product metrics support both unit-volume and revenue-based rankings.
    val productSales = sales.groupBy("ProductName")
      .agg(
        sum(col("Quantity")).as("UnitsSold"),
        sum(col("Revenue")).as("ProductRevenue"),
        countDistinct(col("OrderID")).as("OrderCount")
      )
      .cache()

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

    // Register the same DataFrame as a temporary view to demonstrate Spark SQL.
    sales.createOrReplaceTempView("sales")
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

    productSales.unpersist()
    sales.unpersist()
  }
}
