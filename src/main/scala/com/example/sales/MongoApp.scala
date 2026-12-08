package com.example.sales

import com.mongodb.client.{MongoClients, MongoCollection}
import com.mongodb.client.model.{IndexOptions, Indexes, Sorts, Updates, Filters}
import org.bson.Document
import org.bson.types.Decimal128

import java.math.RoundingMode
import java.time.Instant
import java.util.Date
import scala.collection.JavaConverters._

object MongoApp {
  private val databaseName = "market_day"

  def run(args: Array[String]): Unit = {
    val uri = Option(System.getenv("MONGODB_URI")).filter(_.trim.nonEmpty).getOrElse {
      throw new IllegalStateException(
        "Set MONGODB_URI to your MongoDB Atlas connection string before running MongoDB commands."
      )
    }
    val client = MongoClients.create(uri)
    try {
      val database = client.getDatabase(databaseName)
      val products = database.getCollection("products")
      val customers = database.getCollection("customers")
      val orders = database.getCollection("orders")
      ensureIndexes(products, customers, orders)
      if (args.headOption.contains("server")) MongoWebServer.run(client, products, customers, orders)
      else execute(args.toList, products, customers, orders)
    } finally client.close()
  }

  private def execute(
    args: List[String],
    products: MongoCollection[Document],
    customers: MongoCollection[Document],
    orders: MongoCollection[Document]
  ): Unit = args match {
    case List("add-product", id, name, category, price, stock) =>
      val now = new Date()
      products.insertOne(new Document("product_id", id)
        .append("name", displayText(name))
        .append("category", displayText(category))
        .append("price", money(parseAmount(price, "price")))
        .append("stock", parseNonNegativeInt(stock, "stock"))
        .append("attributes", new Document("featured", false))
        .append("created_at", now)
        .append("updated_at", now))
      println(s"Added product $id.")

    case List("update-product", id, price, stock) =>
      val result = products.updateOne(
        Filters.eq("product_id", id),
        Updates.combine(
          Updates.set("price", money(parseAmount(price, "price"))),
          Updates.set("stock", parseNonNegativeInt(stock, "stock")),
          Updates.set("updated_at", new Date())
        )
      )
      require(result.getMatchedCount > 0, s"No product found with product_id '$id'.")
      println(s"Updated product $id.")

    case List("delete-product", id) =>
      val result = products.deleteOne(Filters.eq("product_id", id))
      require(result.getDeletedCount > 0, s"No product found with product_id '$id'.")
      println(s"Deleted product $id. Existing order item snapshots are retained.")

    case List("add-customer", id, name, email, city) =>
      customers.insertOne(new Document("customer_id", id)
        .append("name", displayText(name))
        .append("email", email)
        .append("address", new Document("city", displayText(city)).append("country", "India"))
        .append("created_at", new Date()))
      println(s"Added customer $id.")

    case List("add-order", orderId, customerId, productId, quantityText) =>
      val quantity = parsePositiveInt(quantityText, "quantity")
      val customer = customers.find(Filters.eq("customer_id", customerId)).first()
      require(customer != null, s"No customer found with customer_id '$customerId'.")
      val product = products.find(Filters.eq("product_id", productId)).first()
      require(product != null, s"No product found with product_id '$productId'.")

      val unitPrice = product.get("price", classOf[Decimal128]).bigDecimalValue()
      val exactUnitPrice = scaledMoney(BigDecimal(unitPrice))
      val total = exactUnitPrice * quantity
      val item = new Document("product_id", productId)
        .append("product_name", product.getString("name"))
        .append("category", product.getString("category"))
        .append("quantity", quantity)
        .append("unit_price", money(exactUnitPrice))
      val customerSnapshot = new Document("name", customer.getString("name"))
        .append("email", customer.getString("email"))

      orders.insertOne(new Document("order_id", orderId)
        .append("customer_id", customerId)
        .append("customer_snapshot", customerSnapshot)
        .append("items", java.util.Collections.singletonList(item))
        .append("order_date", new Date())
        .append("total_amount", money(total))
        .append("status", "placed"))
      println(s"Added order $orderId for ${formatAmount(money(total))}.")

    case List("view", collectionName) =>
      collectionName match {
        case "products" => printDocuments(products, "product_id")
        case "customers" => printDocuments(customers, "customer_id")
        case "orders" => printDocuments(orders, "order_date")
        case _ => usage(s"Unknown collection '$collectionName'.")
      }

    case List("orders-above", amount) =>
      printDocuments(orders.find(Filters.gt("total_amount", money(parseAmount(amount, "amount"))))
        .sort(Sorts.descending("total_amount")))

    case List("orders-by-customer", customerId) =>
      printDocuments(orders.find(Filters.eq("customer_id", customerId))
        .sort(Sorts.descending("order_date")))

    case List("products-by-category", category) =>
      printDocuments(products.find(Filters.eq("category", displayText(category)))
        .sort(Sorts.ascending("name")))

    case List("repeat-customers") =>
      val pipeline = List(
        new Document("$group", new Document("_id", "$customer_id")
          .append("orderCount", new Document("$sum", 1))
          .append("totalSpent", new Document("$sum", "$total_amount"))),
        new Document("$match", new Document("orderCount", new Document("$gt", 1))),
        new Document("$sort", new Document("orderCount", -1))
      )
      aggregate(orders, pipeline).foreach(document => println(document.toJson()))

    case List("report") =>
      printReport(products, customers, orders)

    case List("seed") =>
      seedSampleData(products, customers, orders)

    case _ => usage()
  }

  private def seedSampleData(
    products: MongoCollection[Document],
    customers: MongoCollection[Document],
    orders: MongoCollection[Document]
  ): Unit = {
    val counts = List(products.countDocuments(), customers.countDocuments(), orders.countDocuments())
    require(counts.forall(_ == 0), "Seeding is allowed only when all three collections are empty.")

    val productRecords = List(
      ("P100", "Little Sunshine Vase", "Home", "36.00", 15),
      ("P101", "Market Day Canvas Tote", "Accessories", "28.00", 20),
      ("P102", "Sunday Ceramic Mug", "Home", "24.00", 30),
      ("P103", "A Fresh Start Notebook", "Stationery", "18.00", 25)
    ).map { case (id, name, category, price, stock) =>
      new Document("product_id", id)
        .append("name", name)
        .append("category", category)
        .append("price", money(BigDecimal(price)))
        .append("stock", stock)
        .append("attributes", new Document("featured", false))
        .append("created_at", new Date())
        .append("updated_at", new Date())
    }
    val customerRecords = List(
      ("C001", "Asha Mehta", "asha@example.test", "Delhi"),
      ("C002", "Rohan Kapoor", "rohan@example.test", "Mumbai"),
      ("C003", "Maya Singh", "maya@example.test", "Jaipur")
    ).map { case (id, name, email, city) =>
      new Document("customer_id", id)
        .append("name", name)
        .append("email", email)
        .append("address", new Document("city", city).append("country", "India"))
        .append("created_at", new Date())
    }
    products.insertMany(productRecords.asJava)
    customers.insertMany(customerRecords.asJava)

    val productById = productRecords.map(product => product.getString("product_id") -> product).toMap
    val customerById = customerRecords.map(customer => customer.getString("customer_id") -> customer).toMap
    val orderRecords = List(
      ("O1001", "C001", "P100", 2, "2025-01-05T10:00:00Z"),
      ("O1002", "C002", "P101", 1, "2025-01-12T10:00:00Z"),
      ("O1003", "C001", "P102", 3, "2025-02-03T10:00:00Z"),
      ("O1004", "C003", "P101", 2, "2025-02-14T10:00:00Z"),
      ("O1005", "C002", "P103", 4, "2025-03-02T10:00:00Z"),
      ("O1006", "C001", "P101", 1, "2025-03-10T10:00:00Z"),
      ("O1007", "C003", "P100", 1, "2025-03-15T10:00:00Z"),
      ("O1008", "C001", "P103", 2, "2025-03-20T10:00:00Z")
    ).map { case (id, customerId, productId, quantity, date) =>
      val product = productById(productId)
      val customer = customerById(customerId)
      val unitPrice = product.get("price", classOf[Decimal128])
      val amount = BigDecimal(unitPrice.bigDecimalValue()) * quantity
      val item = new Document("product_id", productId)
        .append("product_name", product.getString("name"))
        .append("category", product.getString("category"))
        .append("quantity", quantity)
        .append("unit_price", unitPrice)
      new Document("order_id", id)
        .append("customer_id", customerId)
        .append("customer_snapshot", new Document("name", customer.getString("name"))
          .append("email", customer.getString("email")))
        .append("items", java.util.Collections.singletonList(item))
        .append("order_date", Date.from(Instant.parse(date)))
        .append("total_amount", money(amount))
        .append("status", "placed")
    }
    orders.insertMany(orderRecords.asJava)
    println("Seeded 4 products, 3 customers, and 8 sample orders.")
  }

  private[sales] def ensureIndexes(
    products: MongoCollection[Document],
    customers: MongoCollection[Document],
    orders: MongoCollection[Document]
  ): Unit = {
    products.createIndex(Indexes.ascending("product_id"), new IndexOptions().unique(true))
    products.createIndex(Indexes.ascending("category"))
    customers.createIndex(Indexes.ascending("customer_id"), new IndexOptions().unique(true))
    orders.createIndex(Indexes.ascending("order_id"), new IndexOptions().unique(true))
    orders.createIndex(Indexes.ascending("customer_id"))
    orders.createIndex(Indexes.ascending("order_date"))
  }

  private def printReport(
    products: MongoCollection[Document],
    customers: MongoCollection[Document],
    orders: MongoCollection[Document]
  ): Unit = {
    println("\n=== MongoDB e-commerce dashboard ===")
    println(s"Total products: ${products.countDocuments()}")
    println(s"Total customers: ${customers.countDocuments()}")
    println(s"Total orders: ${orders.countDocuments()}")

    val revenue = aggregate(orders, List(
      new Document("$group", new Document("_id", null)
        .append("totalRevenue", new Document("$sum", "$total_amount")))
    )).headOption.flatMap(document => Option(document.get("totalRevenue", classOf[Decimal128])))
      .map(_.bigDecimalValue()).getOrElse(java.math.BigDecimal.ZERO)
    println(s"Total revenue: ${formatAmount(revenue)}")

    val topProducts = aggregate(orders, List(
      new Document("$unwind", "$items"),
      new Document("$group", new Document("_id", "$items.product_id")
        .append("productName", new Document("$first", "$items.product_name"))
        .append("unitsSold", new Document("$sum", "$items.quantity"))),
      new Document("$sort", new Document("unitsSold", -1).append("productName", 1)),
      new Document("$limit", 1)
    ))
    val topProduct = topProducts.headOption
      .map(document => s"${document.getString("productName")} (${document.get("unitsSold")})")
      .getOrElse("No sales yet")
    println(s"Top selling product: $topProduct")

    println("\nRevenue by category:")
    aggregate(orders, List(
      new Document("$unwind", "$items"),
      new Document("$group", new Document("_id", "$items.category")
        .append("revenue", new Document("$sum", new Document("$multiply",
          java.util.Arrays.asList("$items.quantity", "$items.unit_price"))))),
      new Document("$sort", new Document("revenue", -1))
    )).foreach(document => println(s"  ${document.getString("_id")}: ${formatAmount(document.get("revenue"))}"))

    println("\nMonthly sales:")
    aggregate(orders, List(
      new Document("$group", new Document("_id", new Document("$dateToString",
        new Document("format", "%Y-%m").append("date", "$order_date")))
        .append("revenue", new Document("$sum", "$total_amount"))
        .append("orderCount", new Document("$sum", 1))),
      new Document("$sort", new Document("_id", 1))
    )).foreach(document =>
      println(s"  ${document.getString("_id")}: ${formatAmount(document.get("revenue"))} " +
        s"(${document.get("orderCount")} orders)")
    )

    println("\nCustomer order statistics:")
    aggregate(orders, List(
      new Document("$group", new Document("_id", "$customer_id")
        .append("orderCount", new Document("$sum", 1))
        .append("totalSpent", new Document("$sum", "$total_amount"))),
      new Document("$lookup", new Document("from", "customers")
        .append("localField", "_id")
        .append("foreignField", "customer_id")
        .append("as", "customer")),
      new Document("$unwind", "$customer"),
      new Document("$project", new Document("_id", 0)
        .append("customerId", "$_id")
        .append("name", "$customer.name")
        .append("orderCount", 1)
        .append("totalSpent", 1)),
      new Document("$sort", new Document("orderCount", -1))
    )).foreach(document =>
      println(s"  ${document.getString("name")}: ${document.get("orderCount")} orders, " +
        s"${formatAmount(document.get("totalSpent"))}")
    )
  }

  private def aggregate(
    collection: MongoCollection[Document],
    pipeline: List[Document]
  ): List[Document] =
    collection.aggregate(pipeline.asJava, classOf[Document])
      .into(new java.util.ArrayList[Document]()).asScala.toList

  private def printDocuments(
    collection: MongoCollection[Document],
    sortField: String
  ): Unit = printDocuments(collection.find().sort(Sorts.ascending(sortField)))

  private def printDocuments(cursor: com.mongodb.client.FindIterable[Document]): Unit = {
    val iterator = cursor.iterator()
    try {
      var found = false
      while (iterator.hasNext) {
        found = true
        println(iterator.next().toJson())
      }
      if (!found) println("No records found.")
    } finally iterator.close()
  }

  private def money(value: BigDecimal): Decimal128 =
    new Decimal128(scaledMoney(value).bigDecimal)

  private def scaledMoney(value: BigDecimal): BigDecimal =
    BigDecimal(value.bigDecimal.setScale(2, RoundingMode.UNNECESSARY))

  private def parseAmount(value: String, label: String): BigDecimal = {
    val amount = try BigDecimal(value)
    catch {
      case _: NumberFormatException => usage(s"$label must be a valid decimal number.")
    }
    require(amount >= 0, s"$label must be zero or greater.")
    scaledMoney(amount)
  }

  private def parsePositiveInt(value: String, label: String): Int = {
    val parsed = parseNonNegativeInt(value, label)
    require(parsed > 0, s"$label must be greater than zero.")
    parsed
  }

  private def parseNonNegativeInt(value: String, label: String): Int = {
    val parsed = try value.toInt
    catch {
      case _: NumberFormatException => usage(s"$label must be a whole number.")
    }
    require(parsed >= 0, s"$label must be zero or greater.")
    parsed
  }

  private def displayText(value: String): String = value.replace('_', ' ')

  private def formatAmount(value: Any): String = value match {
    case decimal: Decimal128 => s"$$${scaledMoney(BigDecimal(decimal.bigDecimalValue())).bigDecimal.toPlainString}"
    case number: java.lang.Number => s"$$${scaledMoney(BigDecimal(number.toString)).bigDecimal.toPlainString}"
    case other => other.toString
  }

  private def usage(message: String): Nothing = {
    if (message.nonEmpty) System.err.println(message)
    System.err.println(
      """MongoDB commands (run with: sbt "run mongo <command>"):
        |  add-product <id> <name_with_underscores> <category> <price> <stock>
        |  update-product <id> <price> <stock>
        |  delete-product <id>
        |  add-customer <id> <name_with_underscores> <email> <city_with_underscores>
        |  add-order <order_id> <customer_id> <product_id> <quantity>
        |  view <products|customers|orders>
        |  orders-above <amount>
        |  orders-by-customer <customer_id>
        |  products-by-category <category>
        |  repeat-customers
        |  report
        |  seed (only when products, customers, and orders are all empty)
        |Set MONGODB_URI to an Atlas connection string first.
        |Seed sample records with: mongosh "$MONGODB_URI" database/init.js
        |""".stripMargin
    )
    throw new IllegalArgumentException("Invalid MongoDB command. See usage above.")
  }

  private def usage(): Nothing = usage("")
}
