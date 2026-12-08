package com.example.sales

import org.apache.spark.graphx.{Edge, Graph}
import org.apache.spark.ml.clustering.KMeans
import org.apache.spark.ml.feature.{StandardScaler, VectorAssembler}
import org.apache.spark.sql.{DataFrame, SparkSession}
import org.apache.spark.sql.functions.{col, window}

import java.util.UUID

object PracticalDemos {
  def runScalaBasics(): Unit = {
    val words: List[String] = List("Spark", "Scala", "DataFrames", "Spark")
    def normalize(input: String): String = input.trim.toLowerCase
    val normalized = words.map(normalize).filter(_.nonEmpty)
    var processed = 0
    normalized.foreach(_ => processed += 1)
    val summary = if (processed > 0) "input is ready" else "input is empty"

    println("\n=== Scala fundamentals ===")
    println(s"Function, immutable values, collection map/filter, mutable counter, if/else: $summary ($processed words)")
  }

  def runWordCount(spark: SparkSession): Unit = {
    val sampleLines = Seq(
      "Spark makes data analysis scalable",
      "Scala makes Spark applications expressive",
      "Spark supports RDD transformations and actions"
    )
    val counts = spark.sparkContext
      .parallelize(sampleLines, 2)
      .flatMap(_.toLowerCase.split("[^a-z0-9]+"))
      .filter(_.nonEmpty)
      .map(word => (word, 1))
      .reduceByKey(_ + _)
    val distinctWords = counts.count()
    val outputPath = s"target/word-count-${UUID.randomUUID()}"
    counts.saveAsTextFile(outputPath)
    val wordCounts = counts.collect().sortBy { case (word, count) => (-count, word) }

    println("\n=== RDD word count ===")
    println("parallelize -> flatMap -> filter -> map -> reduceByKey -> count/saveAsTextFile/collect")
    println(s"Distinct words: $distinctWords")
    println(s"Saved RDD output under $outputPath")
    wordCounts.foreach { case (word, count) => println(f"$word%-16s $count") }
  }

  def runMllib(spark: SparkSession, productSales: DataFrame): Unit = {
    val assembler = new VectorAssembler()
      .setInputCols(Array("UnitsSold", "ProductRevenue"))
      .setOutputCol("rawFeatures")
    val assembled = assembler.transform(productSales)

    val scaler = new StandardScaler()
      .setInputCol("rawFeatures")
      .setOutputCol("features")
      .setWithStd(true)
      .setWithMean(true)
      .fit(assembled)
    val scaled = scaler.transform(assembled)

    val model = new KMeans()
      .setK(3)
      .setSeed(42L)
      .setFeaturesCol("features")
      .setPredictionCol("cluster")
      .fit(scaled)

    println("\n=== MLlib product segments (K-means) ===")
    model.transform(scaled)
      .select("ProductName", "UnitsSold", "ProductRevenue", "cluster")
      .orderBy("cluster", "ProductName")
      .show(15, truncate = false)
    println("Cluster numbers are model labels, not quality grades or business categories.")
  }

  def runGraphX(spark: SparkSession): Unit = {
    val vertices = Seq(
      1L -> "Market Day",
      2L -> "Electronics",
      3L -> "Home & Kitchen",
      4L -> "Wireless Mouse",
      5L -> "Desk Lamp",
      6L -> "USB-C Charger"
    )
    val edges = Seq(
      Edge(1L, 2L, 1),
      Edge(1L, 3L, 1),
      Edge(2L, 4L, 1),
      Edge(2L, 6L, 1),
      Edge(3L, 5L, 1),
      Edge(4L, 1L, 1),
      Edge(5L, 1L, 1),
      Edge(6L, 1L, 1)
    )
    val graph = Graph(
      spark.sparkContext.parallelize(vertices),
      spark.sparkContext.parallelize(edges)
    )
    val ranks = graph.pageRank(0.001).vertices.join(spark.sparkContext.parallelize(vertices))
      .map { case (_, (rank, name)) => (name, rank) }
      .collect()
      .sortBy { case (name, rank) => (-rank, name) }

    println("\n=== GraphX PageRank on a toy product graph ===")
    ranks.foreach { case (name, rank) => println(f"$name%-20s $rank%.4f") }
    println(
      "This small synthetic graph demonstrates GraphX APIs; it is not a customer recommendation model."
    )
  }

  def runStructuredStreaming(spark: SparkSession): Unit = {
    val checkpoint = "target/checkpoints/rate-stream-demo"
    val events = spark.readStream
      .format("rate")
      .option("rowsPerSecond", 3)
      .option("numPartitions", 1)
      .load()
    val windowedCounts = events
      .withWatermark("timestamp", "10 seconds")
      .groupBy(window(col("timestamp"), "5 seconds"))
      .count()

    val query = windowedCounts.writeStream
      .outputMode("update")
      .format("console")
      .option("truncate", "false")
      .option("checkpointLocation", checkpoint)
      .trigger(org.apache.spark.sql.streaming.Trigger.ProcessingTime("1 second"))
      .start()

    try {
      val finished = query.awaitTermination(5000L)
      if (!finished) println("Stopping the bounded streaming demo after five seconds.")
    } finally {
      query.stop()
    }
    println(s"Checkpoint location: $checkpoint")
  }
}
