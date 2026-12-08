package com.example.sales

import com.mongodb.MongoWriteException
import com.mongodb.client.MongoCollection
import com.mongodb.client.model.{Filters, Sorts}
import com.sun.net.httpserver.{HttpExchange, HttpServer}
import org.bson.Document
import org.bson.types.Decimal128

import java.io.ByteArrayOutputStream
import java.net.{InetSocketAddress, URLDecoder}
import java.nio.charset.StandardCharsets
import java.util.Date
import java.util.concurrent.{CountDownLatch, Executors}
import scala.collection.JavaConverters._
import scala.util.control.NonFatal

object MongoWebServer {
  private val bindAddress = "127.0.0.1"
  private val port = 8766
  private val publicOrigin = "https://marketday-store.centralindia.cloudapp.azure.com"
  private val maxBodyBytes = 16 * 1024
  private val maxRecords = 500

  def run(
    client: com.mongodb.client.MongoClient,
    products: MongoCollection[Document],
    customers: MongoCollection[Document],
    orders: MongoCollection[Document]
  ): Unit = {
    val server = HttpServer.create(new InetSocketAddress(bindAddress, port), 32)
    server.createContext("/api/mongodb", exchange => handle(exchange, products, customers, orders))
    server.setExecutor(Executors.newFixedThreadPool(4))
    val stopped = new CountDownLatch(1)
    Runtime.getRuntime.addShutdownHook(new Thread(() => {
      server.stop(1)
      client.close()
      stopped.countDown()
    }))
    server.start()
    println(s"MongoDB web API listening on $bindAddress:$port")
    stopped.await()
  }

  private def handle(
    exchange: HttpExchange,
    products: MongoCollection[Document],
    customers: MongoCollection[Document],
    orders: MongoCollection[Document]
  ): Unit = {
    exchange.getResponseHeaders.set("Content-Type", "application/json; charset=utf-8")
    exchange.getResponseHeaders.set("Cache-Control", "no-store")
    exchange.getResponseHeaders.set("X-Content-Type-Options", "nosniff")

    try {
      val method = exchange.getRequestMethod
      val path = exchange.getRequestURI.getPath
      if (Set("POST", "PUT", "DELETE").contains(method)) {
        require(
          exchange.getRequestHeaders.getFirst("Origin") == publicOrigin,
          "Request origin is not allowed."
        )
        require(
          exchange.getRequestHeaders.getFirst("X-Panel-Request") == "1",
          "The panel request header is required."
        )
      }

      val (status, response) = (method, path) match {
        case ("GET", "/api/mongodb/products") =>
          (200, data(products.find().sort(Sorts.ascending("name")).limit(maxRecords).iterator().asScala.map(publicProduct).toList))

        case ("GET", "/api/mongodb/dashboard") =>
          (200, publicDashboard(products, customers, orders))

        case ("GET", "/api/mongodb/admin/report") =>
          (200, privateReport(products, customers, orders))

        case ("GET", "/api/mongodb/admin/products") =>
          (200, data(products.find().sort(Sorts.ascending("product_id")).limit(maxRecords).iterator().asScala.map(publicProduct).toList))

        case ("GET", "/api/mongodb/admin/customers") =>
          (200, data(customers.find().sort(Sorts.ascending("customer_id")).limit(maxRecords).iterator().asScala.map(customerJson).toList))

        case ("GET", "/api/mongodb/admin/orders") =>
          (200, data(orders.find().sort(Sorts.descending("order_date")).limit(maxRecords).iterator().asScala.map(orderJson).toList))

        case ("GET", "/api/mongodb/admin/query/orders-above") =>
          val amount = queryParameter(exchange, "amount")
          (200, data(orders.find(Filters.gt("total_amount", money(amount)))
            .sort(Sorts.descending("total_amount")).limit(maxRecords).iterator().asScala.map(orderJson).toList))

        case ("GET", "/api/mongodb/admin/query/orders-by-customer") =>
          val customerId = queryParameter(exchange, "customer_id")
          (200, data(orders.find(Filters.eq("customer_id", customerId))
            .sort(Sorts.descending("order_date")).limit(maxRecords).iterator().asScala.map(orderJson).toList))

        case ("GET", "/api/mongodb/admin/query/products-by-category") =>
          val category = queryParameter(exchange, "category")
          (200, data(products.find(Filters.eq("category", category))
            .sort(Sorts.ascending("name")).limit(maxRecords).iterator().asScala.map(publicProduct).toList))

        case ("GET", "/api/mongodb/admin/query/repeat-customers") =>
          (200, data(aggregate(orders, List(
            new Document("$group", new Document("_id", "$customer_id")
              .append("order_count", new Document("$sum", 1))
              .append("total_spent", new Document("$sum", "$total_amount"))),
            new Document("$match", new Document("order_count", new Document("$gt", 1))),
            new Document("$sort", new Document("order_count", -1))
          )).map(document =>
            new Document("customer_id", document.getString("_id"))
              .append("order_count", document.get("order_count"))
              .append("total_spent", amountString(document.get("total_spent")))
          )))

        case ("POST", "/api/mongodb/admin/products") =>
          val input = readDocument(exchange)
          val id = requiredString(input, "product_id")
          val name = requiredString(input, "name")
          val category = requiredString(input, "category")
          val price = money(requiredString(input, "price"))
          val stock = requiredNonNegativeInt(input, "stock")
          val now = new Date()
          products.insertOne(new Document("product_id", id)
            .append("name", name)
            .append("category", category)
            .append("price", price)
            .append("stock", stock)
            .append("attributes", new Document("featured", false))
            .append("created_at", now)
            .append("updated_at", now))
          (201, success(s"Added product $id."))

        case ("POST", "/api/mongodb/admin/customers") =>
          val input = readDocument(exchange)
          val id = requiredString(input, "customer_id")
          val name = requiredString(input, "name")
          val email = requiredString(input, "email")
          val city = requiredString(input, "city")
          customers.insertOne(new Document("customer_id", id)
            .append("name", name)
            .append("email", email)
            .append("address", new Document("city", city).append("country", "India"))
            .append("created_at", new Date()))
          (201, success(s"Added customer $id."))

        case ("POST", "/api/mongodb/admin/orders") =>
          val input = readDocument(exchange)
          val orderId = requiredString(input, "order_id")
          val customerId = requiredString(input, "customer_id")
          val productId = requiredString(input, "product_id")
          val quantity = requiredPositiveInt(input, "quantity")
          val customer = customers.find(Filters.eq("customer_id", customerId)).first()
          if (customer == null) throw new NoSuchElementException(s"Customer '$customerId' was not found.")
          val product = products.find(Filters.eq("product_id", productId)).first()
          if (product == null) throw new NoSuchElementException(s"Product '$productId' was not found.")
          val unitPrice = product.get("price", classOf[Decimal128]).bigDecimalValue()
          val exactPrice = BigDecimal(unitPrice.setScale(2, java.math.RoundingMode.UNNECESSARY))
          val total = exactPrice * quantity
          val item = new Document("product_id", productId)
            .append("product_name", product.getString("name"))
            .append("category", product.getString("category"))
            .append("quantity", quantity)
            .append("unit_price", new Decimal128(unitPrice))
          val snapshot = new Document("name", customer.getString("name"))
            .append("email", customer.getString("email"))
          orders.insertOne(new Document("order_id", orderId)
            .append("customer_id", customerId)
            .append("customer_snapshot", snapshot)
            .append("items", java.util.Collections.singletonList(item))
            .append("order_date", new Date())
            .append("total_amount", money(total.bigDecimal.toPlainString))
            .append("status", "placed"))
          (201, success(s"Added order $orderId."))

        case ("PUT", path) if path.startsWith("/api/mongodb/admin/products/") =>
          val id = decode(path.stripPrefix("/api/mongodb/admin/products/"))
          require(id.nonEmpty && !id.contains("/"), "A valid product_id is required.")
          val input = readDocument(exchange)
          val result = products.updateOne(
            Filters.eq("product_id", id),
            new Document("$set", new Document("name", requiredString(input, "name"))
              .append("category", requiredString(input, "category"))
              .append("price", money(requiredString(input, "price")))
              .append("stock", requiredNonNegativeInt(input, "stock"))
              .append("updated_at", new Date()))
          )
          if (result.getMatchedCount == 0) throw new NoSuchElementException(s"Product '$id' was not found.")
          (200, success(s"Updated product $id."))

        case ("DELETE", path) if path.startsWith("/api/mongodb/admin/products/") =>
          val id = decode(path.stripPrefix("/api/mongodb/admin/products/"))
          require(id.nonEmpty && !id.contains("/"), "A valid product_id is required.")
          val result = products.deleteOne(Filters.eq("product_id", id))
          if (result.getDeletedCount == 0) throw new NoSuchElementException(s"Product '$id' was not found.")
          (200, success(s"Deleted product $id; order snapshots remain intact."))

        case _ => (404, error("Not found."))
      }
      sendJson(exchange, status, response)
    } catch {
      case _: IllegalArgumentException =>
        sendJson(exchange, 400, error("Invalid request. Check the submitted fields and values."))
      case notFound: NoSuchElementException =>
        sendJson(exchange, 404, error(notFound.getMessage))
      case writeError: MongoWriteException if writeError.getError.getCode == 11000 =>
        sendJson(exchange, 409, error("That record ID already exists."))
      case NonFatal(failure) =>
        System.err.println(s"MongoDB API request failed: ${failure.getMessage}")
        sendJson(exchange, 500, error("The database request failed. Check the server logs."))
    } finally exchange.close()
  }

  private def publicDashboard(
    products: MongoCollection[Document],
    customers: MongoCollection[Document],
    orders: MongoCollection[Document]
  ): Document = {
    val report = privateReport(products, customers, orders)
    val customerStats = report.getList("customer_order_statistics", classOf[Document]).asScala
    val repeatCustomers = customerStats.count(_.getInteger("order_count") > 1)
    val activeCustomers = customerStats.size
    val averageOrders = if (activeCustomers == 0) "0.00"
      else f"${customerStats.map(_.getInteger("order_count").intValue()).sum.toDouble / activeCustomers}%.2f"
    new Document("total_products", report.get("total_products"))
      .append("total_customers", report.get("total_customers"))
      .append("total_orders", report.get("total_orders"))
      .append("total_revenue", report.get("total_revenue"))
      .append("top_selling_product", report.get("top_selling_product"))
      .append("top_selling_products", report.get("top_selling_products"))
      .append("revenue_by_category", report.get("revenue_by_category"))
      .append("monthly_sales", report.get("monthly_sales"))
      .append("customer_activity", new Document("repeat_customers", repeatCustomers)
        .append("average_orders_per_customer", averageOrders))
  }

  private def privateReport(
    products: MongoCollection[Document],
    customers: MongoCollection[Document],
    orders: MongoCollection[Document]
  ): Document = {
    val totalRevenue = aggregate(orders, List(
      new Document("$group", new Document("_id", null)
        .append("amount", new Document("$sum", "$total_amount")))
    )).headOption.map(_.get("amount")).map(amountString).getOrElse("0.00")

    val topProducts = aggregate(orders, List(
      new Document("$unwind", "$items"),
      new Document("$group", new Document("_id", "$items.product_id")
        .append("name", new Document("$first", "$items.product_name"))
        .append("category", new Document("$first", "$items.category"))
        .append("units_sold", new Document("$sum", "$items.quantity"))
        .append("revenue", new Document("$sum", new Document("$multiply",
          java.util.Arrays.asList("$items.quantity", "$items.unit_price"))))),
      new Document("$sort", new Document("units_sold", -1).append("name", 1)),
      new Document("$limit", 10)
    )).map(document =>
      new Document("product_id", document.getString("_id"))
        .append("name", document.getString("name"))
        .append("category", document.getString("category"))
        .append("units_sold", document.get("units_sold"))
        .append("revenue", amountString(document.get("revenue")))
    )

    val categoryRevenue = aggregate(orders, List(
      new Document("$unwind", "$items"),
      new Document("$group", new Document("_id", "$items.category")
        .append("revenue", new Document("$sum", new Document("$multiply",
          java.util.Arrays.asList("$items.quantity", "$items.unit_price"))))),
      new Document("$sort", new Document("revenue", -1))
    )).map(document =>
      new Document("category", document.getString("_id"))
        .append("revenue", amountString(document.get("revenue")))
    )

    val monthlySales = aggregate(orders, List(
      new Document("$group", new Document("_id", new Document("$dateToString",
        new Document("format", "%Y-%m").append("date", "$order_date")))
        .append("revenue", new Document("$sum", "$total_amount"))
        .append("orders", new Document("$sum", 1))),
      new Document("$sort", new Document("_id", 1))
    )).map(document =>
      new Document("month", document.getString("_id"))
        .append("orders", document.get("orders"))
        .append("revenue", amountString(document.get("revenue")))
    )

    val customerStats = aggregate(orders, List(
      new Document("$group", new Document("_id", "$customer_id")
        .append("order_count", new Document("$sum", 1))
        .append("total_spent", new Document("$sum", "$total_amount"))),
      new Document("$lookup", new Document("from", "customers")
        .append("localField", "_id")
        .append("foreignField", "customer_id")
        .append("as", "customer")),
      new Document("$unwind", "$customer"),
      new Document("$project", new Document("_id", 0)
        .append("customer_id", "$_id")
        .append("name", "$customer.name")
        .append("order_count", 1)
        .append("total_spent", 1)),
      new Document("$sort", new Document("order_count", -1))
    )).map(document =>
      new Document("customer_id", document.getString("customer_id"))
        .append("name", document.getString("name"))
        .append("order_count", document.get("order_count"))
        .append("total_spent", amountString(document.get("total_spent")))
    )

    new Document("total_products", products.countDocuments())
      .append("total_customers", customers.countDocuments())
      .append("total_orders", orders.countDocuments())
      .append("total_revenue", totalRevenue)
      .append("top_selling_product", topProducts.headOption.orNull)
      .append("top_selling_products", topProducts.asJava)
      .append("revenue_by_category", categoryRevenue.asJava)
      .append("monthly_sales", monthlySales.asJava)
      .append("customer_order_statistics", customerStats.asJava)
  }

  private def publicProduct(product: Document): Document =
    new Document("product_id", product.getString("product_id"))
      .append("name", product.getString("name"))
      .append("category", product.getString("category"))
      .append("price", amountString(product.get("price")))
      .append("stock", product.getInteger("stock", 0))

  private def customerJson(customer: Document): Document =
    new Document("customer_id", customer.getString("customer_id"))
      .append("name", customer.getString("name"))
      .append("email", customer.getString("email"))
      .append("address", Option(customer.get("address", classOf[Document])).orNull)
      .append("created_at", dateString(customer.get("created_at")))

  private def orderJson(order: Document): Document = {
    val items = Option(order.getList("items", classOf[Document])).map(_.asScala.toList).getOrElse(Nil).map(item =>
      new Document("product_id", item.getString("product_id"))
        .append("product_name", item.getString("product_name"))
        .append("category", item.getString("category"))
        .append("quantity", item.getInteger("quantity"))
        .append("unit_price", amountString(item.get("unit_price")))
    )
    new Document("order_id", order.getString("order_id"))
      .append("customer_id", order.getString("customer_id"))
      .append("customer_snapshot", Option(order.get("customer_snapshot", classOf[Document])).orNull)
      .append("items", items.asJava)
      .append("order_date", dateString(order.get("order_date")))
      .append("total_amount", amountString(order.get("total_amount")))
      .append("status", order.getString("status"))
  }

  private def aggregate(
    collection: MongoCollection[Document],
    pipeline: List[Document]
  ): List[Document] =
    collection.aggregate(pipeline.asJava, classOf[Document])
      .into(new java.util.ArrayList[Document]()).asScala.toList

  private def readDocument(exchange: HttpExchange): Document = {
    val output = new ByteArrayOutputStream()
    val input = exchange.getRequestBody
    val buffer = new Array[Byte](4096)
    var total = 0
    var read = input.read(buffer)
    while (read != -1) {
      total += read
      if (total > maxBodyBytes) throw new IllegalArgumentException("Request body is too large.")
      output.write(buffer, 0, read)
      read = input.read(buffer)
    }
    val body = new String(output.toByteArray, StandardCharsets.UTF_8)
    require(body.nonEmpty, "A JSON request body is required.")
    try Document.parse(body)
    catch {
      case NonFatal(_) => throw new IllegalArgumentException("Request body must contain valid JSON.")
    }
  }

  private def requiredString(document: Document, field: String): String = {
    val value = Option(document.get(field)).map(_.toString.trim).getOrElse("")
    require(value.nonEmpty && value.length <= 200, s"$field is required and must be at most 200 characters.")
    value
  }

  private def requiredNonNegativeInt(document: Document, field: String): Int = {
    val value = Option(document.get(field)).getOrElse {
      throw new IllegalArgumentException(s"$field is required.")
    }
    val parsed = try value.toString.toInt
    catch {
      case _: NumberFormatException => throw new IllegalArgumentException(s"$field must be a whole number.")
    }
    require(parsed >= 0, s"$field must be zero or greater.")
    parsed
  }

  private def requiredPositiveInt(document: Document, field: String): Int = {
    val parsed = requiredNonNegativeInt(document, field)
    require(parsed > 0, s"$field must be greater than zero.")
    parsed
  }

  private def money(value: String): Decimal128 = {
    val parsed = try BigDecimal(value)
    catch {
      case _: NumberFormatException => throw new IllegalArgumentException("Amount must be a valid decimal.")
    }
    require(parsed >= 0, "Amount must be zero or greater.")
    val scaled = try parsed.bigDecimal.setScale(2, java.math.RoundingMode.UNNECESSARY)
    catch {
      case _: ArithmeticException =>
        throw new IllegalArgumentException("Amounts must have no more than two decimal places.")
    }
    new Decimal128(scaled)
  }

  private def amountString(value: Any): String = value match {
    case decimal: Decimal128 => decimal.bigDecimalValue().setScale(2, java.math.RoundingMode.UNNECESSARY).toPlainString
    case number: java.lang.Number =>
      BigDecimal(number.toString).bigDecimal.setScale(2, java.math.RoundingMode.UNNECESSARY).toPlainString
    case other => other.toString
  }

  private def dateString(value: Any): String = value match {
    case date: Date => date.toInstant.toString
    case null => ""
    case other => other.toString
  }

  private def queryParameter(exchange: HttpExchange, name: String): String = {
    val params = Option(exchange.getRequestURI.getRawQuery).toList
      .flatMap(_.split("&").toList)
      .flatMap { pair =>
        pair.split("=", 2) match {
          case Array(key, value) => Some(decode(key) -> decode(value))
          case _ => None
        }
      }.toMap
    params.get(name).filter(_.nonEmpty).getOrElse {
      throw new IllegalArgumentException(s"Query parameter '$name' is required.")
    }
  }

  private def decode(value: String): String =
    URLDecoder.decode(value, StandardCharsets.UTF_8.name())

  private def data(values: List[Document]): Document =
    new Document("data", values.asJava)

  private def success(message: String): Document =
    new Document("ok", true).append("message", message)

  private def error(message: String): Document =
    new Document("error", message)

  private def sendJson(exchange: HttpExchange, status: Int, document: Document): Unit = {
    val bytes = document.toJson().getBytes(StandardCharsets.UTF_8)
    exchange.sendResponseHeaders(status, bytes.length.toLong)
    val output = exchange.getResponseBody
    output.write(bytes)
    output.close()
  }
}
