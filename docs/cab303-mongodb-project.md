# CAB303 E-Commerce MongoDB Project

## Project summary

This project uses MongoDB Atlas as the primary database for a small e-commerce
catalogue and order-analysis application. Scala and the MongoDB synchronous
Java driver provide the CRUD, query, aggregation, and dashboard commands. The
older Spark coursework remains in the repository as a separate optional
module; it is not part of this MongoDB data path.

The sample data is synthetic and for coursework demonstration only. The
included seed script is repeatable and only upserts the sample IDs; it does not
drop collections or remove unrelated records.

## Folder structure

```text
build.sbt
database/
  init.js                                  # mongosh sample data + indexes
src/main/scala/com/example/sales/
  Main.scala                               # routes the mongo command
  MongoApp.scala                           # Atlas connection, CRUD, queries, pipelines
  PracticalDemos.scala                     # optional earlier Spark demonstrations
docs/
  cab303-mongodb-project.md                # this design and implementation guide
web/
  mongodb-dashboard.html                   # live public dashboard with sample fallback
  mongodb-dashboard.js                     # fetches public, anonymized aggregates
  panel/mongodb/                            # private CRUD/report web interface
deploy/
  market-day-mongodb-api.service            # localhost-only API service
  nginx-panel-locations.conf                # protected API proxy + public GET routes
```

## Atlas setup

1. Create a MongoDB Atlas project and cluster.
2. Create a database user with read/write access to the `market_day` database.
3. Add the development machine's IP to the Atlas network access list. Avoid
   unrestricted network access for a real deployment.
4. Copy the Atlas application's **Drivers** connection URI and select the
   `market_day` database in its path. Keep the password private and URL-encode
   reserved characters in it.
5. Create `.env` from the template only if it does not exist, add the Atlas
   URI, then load it into the terminal running SBT:

   ```bash
   test -f .env || cp .env.example .env
   # Edit .env; do not overwrite an existing URI.
   set -a
   . ./.env
   set +a
   ```

   The real `.env` is ignored by Git. Do not commit it, put it in browser
   JavaScript, or print it in logs. The application reads only `MONGODB_URI`;
   it does not have a hard-coded credential or success-shaped local fallback.

The deployed API runs only on `127.0.0.1:8766`. Nginx exposes read-only
product/catalogue and aggregate dashboard endpoints publicly; all CRUD,
customer records, order records, and detailed customer statistics are behind
the existing private `/panel/` Basic Auth. Writes also require the expected
site origin and a panel request header. The Atlas URI remains in the server's
ignored `.env` and is never sent to the browser.

6. Seed sample documents and indexes using one of these methods:

   ```bash
   mongosh "$MONGODB_URI" database/init.js
   ```

   Re-running the mongosh script refreshes the eight named sample orders and the
   related sample products/customers by ID. It leaves other records intact.

## MongoDB document model

### `products`

```javascript
{
  product_id: "P100",               // unique application ID
  name: "Little Sunshine Vase",
  category: "Home",
  price: Decimal128("36.00"),
  stock: 15,
  attributes: { featured: false },  // embedded product attributes
  created_at: ISODate("..."),
  updated_at: ISODate("...")
}
```

### `customers`

```javascript
{
  customer_id: "C001",              // unique application ID
  name: "Asha Mehta",
  email: "asha@example.test",
  address: { city: "Delhi", country: "India" }, // embedded, bounded address
  created_at: ISODate("...")
}
```

### `orders`

```javascript
{
  order_id: "O1001",                // unique application ID
  customer_id: "C001",              // reference to customers.customer_id
  customer_snapshot: {              // embedded historical display snapshot
    name: "Asha Mehta",
    email: "asha@example.test"
  },
  items: [{
    product_id: "P100",             // reference to products.product_id
    product_name: "Little Sunshine Vase",
    category: "Home",
    quantity: 2,
    unit_price: Decimal128("36.00") // price snapshot at time of sale
  }],
  order_date: ISODate("2025-01-05T10:00:00Z"),
  total_amount: Decimal128("72.00"),
  status: "placed"
}
```

Customer and product relationships are references because those entities are
queried and managed independently. Order line items, address and the bounded
customer display snapshot are embedded because they are read with their parent
and preserve the values relevant when an order was placed. Monetary values use
`Decimal128`, not binary floating point. Product deletion therefore does not
erase its historical order snapshots.

## Running the application

From the project root, after exporting `MONGODB_URI`:

```bash
sbt compile
sbt "run mongo report"
sbt "run mongo view products"
sbt "run mongo view customers"
sbt "run mongo view orders"
```

Text arguments use underscores in place of spaces. Example CRUD operations:

```bash
sbt "run mongo add-product P200 Desk_Lamp Home 49.95 12"
sbt "run mongo update-product P200 44.95 8"
sbt "run mongo delete-product P200"
sbt "run mongo add-customer C010 Sam_Lee sam@example.test Bengaluru"
sbt "run mongo add-order O2001 C010 P100 1"
```

The application verifies the referenced customer and product before creating
an order, computes the order total from the product price, and stores an
immutable price/name/category snapshot in its embedded item. Duplicate IDs
are rejected by unique indexes. The sample command set is intentionally small
and is not an authenticated public web API.

## Queries

```bash
sbt "run mongo orders-above 50"
sbt "run mongo orders-by-customer C001"
sbt "run mongo products-by-category Home"
sbt "run mongo repeat-customers"
```

These demonstrate a comparison query, reference lookup by customer, category
filtering and a `$group`/`$match` aggregation for customers with more than one
order. The order and category query fields have indexes for their access
patterns.

## Aggregation framework

`sbt "run mongo report"` executes these server-side pipelines:

| Requirement | Pipeline operations |
|---|---|
| Total revenue | `$group` with `$sum: "$total_amount"` |
| Revenue by category | `$unwind` items, `$group` by item category and sum quantity × unit price |
| Top-selling products | `$unwind`, group by product ID, sum units, sort and limit |
| Monthly sales | Group by `$dateToString` on `order_date`, sum revenue and count orders |
| Customer order statistics | Group by customer ID, `$lookup` customer, `$unwind`, `$project`, sort |
| Customers with multiple orders | Group by customer ID, `$match` order count greater than one |

The calculations run on the MongoDB server, and the CLI displays aggregate
results without loading every order into the Scala process.

## Indexes

Indexes are created idempotently both by the Atlas initialization script and
when the Scala MongoDB command starts:

| Collection | Index | Purpose |
|---|---|---|
| `products` | unique `product_id` | Fast product reference and duplicate prevention |
| `products` | `category` | Category filtering |
| `customers` | unique `customer_id` | Fast customer reference and duplicate prevention |
| `orders` | unique `order_id` | Duplicate order prevention |
| `orders` | `customer_id` | Customer order queries |
| `orders` | `order_date` | Time-based sorting and analysis |

## Dashboard/report

Open `https://marketday-store.centralindia.cloudapp.azure.com/mongodb-dashboard.html`
to view the public report. When the API is healthy it displays live Atlas
counts, revenue, category and monthly summaries, top products, and anonymized
customer activity. Its seeded sample snapshot remains visible if the API is
unavailable. The private admin page is
`https://marketday-store.centralindia.cloudapp.azure.com/panel/mongodb/` and
requires the existing presenter-panel login. The dashboard never receives
database credentials or customer names.

For a local presentation server, run `sbt "run mongo-server"` after loading
`.env` into the shell. To insert the included sample data from Scala, run
`sbt "run mongo seed"`; seeding refuses to proceed unless all three
collections are empty. The `mongosh` script remains available as an alternative.

## Learning outcomes and scope

- **Data modeling:** embedded addresses, item arrays, historical snapshots,
  and references between independently managed entities.
- **CRUD:** insert/update/delete products, add customers and orders, and view
  collection records.
- **Querying:** amount thresholds, customer orders, product categories and
  repeat-order customers.
- **Aggregation:** revenue, category sales, top products, monthly totals and
  customer statistics.
- **Indexing:** unique identity indexes and indexes for the requested query
  fields.
- **MongoDB integration:** a Scala application connects to Atlas using an
  environment-provided URI and the official synchronous MongoDB driver.

This one-day coursework implementation demonstrates database operations; it
does not include authentication/authorization for end users, payments,
inventory reservation transactions, automated backups or production API
deployment. Atlas access should be limited to a database user and network
origin appropriate for the demonstration.
