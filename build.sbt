ThisBuild / version := "1.0.0"
ThisBuild / scalaVersion := "2.12.18"

lazy val root = (project in file("."))
  .settings(
    name := "ecommerce-sales-analysis-spark-scala",
    Compile / mainClass := Some("com.example.sales.Main"),
    libraryDependencies ++= Seq(
      "org.apache.spark" %% "spark-sql" % "3.5.1"
    )
  )
