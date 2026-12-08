# CAB303 MongoDB Presentation Guide

**Project:** E-Commerce Sales Management and Analysis with MongoDB<br>
**Presenters:** Abhiyash Thakur and Aryan<br>
**Course:** CAB303 · BCA Data Science · Semester 3<br>
**Institution:** Lovely Professional University (LPU)
**Suggested duration:** 6-8 minutes, including the live demo

## Before presenting

- Open the public [Market Day homepage](https://marketday-store.centralindia.cloudapp.azure.com/).
- Open the [live dashboard](https://marketday-store.centralindia.cloudapp.azure.com/mongodb-dashboard.html).
- Confirm the MongoDB API service is running and Atlas is reachable.
- Open the private [MongoDB admin panel](https://marketday-store.centralindia.cloudapp.azure.com/panel/mongodb/) and authenticate with the existing panel credentials. Do not put that password in the slides.
- Keep the slide deck, this guide, and a backup terminal command ready. Do not show `.env`, the Atlas URI, API logs containing connection details, or private credentials.
- Use synthetic demonstration records only. Checkout and payments are disabled.

## Slide-by-slide speaking notes

### 1. MongoDB E-Commerce Sales Demo — 30 seconds

Introduce the e-commerce domain and the CAB303 learning goals. Explain that
MongoDB Atlas is the database, and Scala with the official synchronous MongoDB
driver implements the operations and reports.

### 2. A live Atlas-backed app — 45 seconds

Trace the browser-to-Nginx-to-Scala API-to-Atlas path. The public site reads
the product catalogue and anonymized summary metrics. The API listens only on
localhost. The admin panel and all write operations are protected by the
existing HTTP Basic Authentication. The MongoDB URI is server-side only.

### 3. Data model — 60 seconds

Explain the three collections:

- `products` have a unique `product_id`, category, stock, and Decimal128 price.
- `customers` have a unique `customer_id` and an embedded address.
- `orders` reference the customer and products, while embedding purchase-time
  item and customer snapshots.

Embedding keeps bounded data available with the parent document and preserves
the price/name at purchase time. References connect independently managed
customers and products.

### 4. Live data flow — 45 seconds

Describe the flow: configure the URI privately, connect the Scala driver, use
indexed CRUD and query operations, then run MongoDB aggregation pipelines.
Public endpoints expose catalogue records and anonymized aggregates; personal
customer/order details and writes remain behind authentication.

### 5. Scala aggregation example — 60 seconds

Walk through the code: unwind `items`, group by category, and sum quantities
and line revenue. MongoDB performs the aggregation server-side. Monetary
values use Decimal128 rather than binary floating point.

### 6. Sample results — 45 seconds

The deterministic seed contains 4 products, 3 customers, and 8 orders with
$400.00 total revenue. A Fresh Start Notebook sells 6 units; Home leads
category revenue at $180.00; March is the strongest month at $172.00. The
deployed dashboard reads the current Atlas data, while these slide figures
describe the seed dataset.

### 7. Live demo — about 2 minutes

1. Show the homepage catalogue loaded from MongoDB.
2. Open the dashboard and point out revenue, category, monthly, and top-product results.
3. Open `/panel/mongodb/` and authenticate using the existing private panel login.
4. Add a temporary product, update it, and delete it.
5. View records and run the order-amount or repeat-customer query.
6. Point out that the dashboard refreshes from Atlas and the public API does not expose customer details.

Do not use the public shopping bag to claim that an order was saved. It remains
browser-local; checkout and payments are intentionally disabled.

### 8. Takeaways — 30 seconds

Summarize document modeling, CRUD, indexed queries, and the aggregation
framework. Be transparent that all demo data is synthetic and that the
original Spark CSV analysis remains a separate optional module rather than an
Atlas connector.

## Backup demo commands

From the project directory, after loading the existing `.env` into the shell:

```bash
set -a
. ./.env
set +a
sbt "run mongo report"
```

The Scala API seed command inserts the sample dataset only if **all three
collections are empty**:

```bash
sbt "run mongo seed"
```

Use the admin panel for CRUD demonstrations. The public page is read-only.

## Questions to prepare for

**Why embed order items instead of referencing every line?**<br>
The order is commonly read with its line items, and the embedded snapshot
preserves the purchase-time product name, category, and price.

**Why reference customers?**<br>
Customers are managed independently and can have many orders. A stable
`customer_id` avoids duplicating the full customer document in every order.

**What does Decimal128 solve?**<br>
It stores decimal monetary values without the binary floating-point rounding
behavior of a `double`.

**Which indexes are used?**<br>
Unique indexes on product, customer, and order IDs; regular indexes on product
category and order customer/date fields.

**What is an aggregation pipeline?**<br>
A sequence of server-side stages. This project uses `$unwind`, `$group`,
`$lookup`, `$project`, `$sort`, and `$limit` for sales and customer reports.

**Is this a real shop?**<br>
No. The records are synthetic; checkout and payments are disabled. The public
catalogue and dashboard are read-only, and administrative writes require
authentication.
