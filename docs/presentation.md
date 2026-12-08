# CAB303 MongoDB Presentation: 6–8 Minutes

This speaking guide follows the eight-slide deck in
[`cab303-mongodb-presentation.pptx`](cab303-mongodb-presentation.pptx). The
included records are synthetic. Dashboard values are live; figures on slide 6
describe the deterministic sample dataset.

## Slide 1 — MongoDB E-Commerce Sales Demo (30 seconds)

Introduce the e-commerce project and its CAB303 goals: MongoDB data modeling,
CRUD, queries, indexes, and aggregation. MongoDB Atlas stores the data, and
Scala with the official MongoDB driver implements the operations and reports.

## Slide 2 — A live Atlas-backed app (45 seconds)

Trace the flow: browser → Nginx → Scala API → MongoDB Atlas. The public site
reads the catalogue and anonymized summary metrics. The admin panel and all
write operations require authentication. The API listens only on localhost,
and the Atlas URI remains server-side.

## Slide 3 — Data model (60 seconds)

Describe the three collections:

- `products`: unique `product_id`, category, stock, and Decimal128 price.
- `customers`: unique `customer_id` and an embedded address.
- `orders`: customer/product references plus embedded purchase-time snapshots.

Explain the tradeoff: references connect independently managed records, while
embedding bounded, commonly read data keeps it with the order. The item
snapshot also preserves its purchase-time name and price if a product changes.

## Slide 4 — Live data flow (45 seconds)

Explain that the server reads the MongoDB URI privately, connects with the
Scala driver, then performs CRUD and indexed queries. MongoDB aggregation
pipelines produce reports. Public routes return catalogue data and aggregate
metrics; customer/order details and writes stay behind authentication.

## Slide 5 — Scala aggregation example (60 seconds)

Walk through the code: unwind the order `items`, group them by category, and
sum quantities and line revenue. MongoDB executes the pipeline server-side.
Mention Decimal128 for monetary values and the embedded order snapshot.

## Slide 6 — Sample results (45 seconds)

The seed data contains 4 products, 3 customers, and 8 orders totaling **$400**.
A Fresh Start Notebook leads with 6 units. Home has the highest category
revenue at **$180**, and March is the strongest month at **$172**. Clarify that
the dashboard reads current Atlas data; these slide figures summarize the
included seed dataset.

## Slide 7 — Live demo (about 2 minutes)

1. Open the public storefront and show the Atlas-loaded catalogue.
2. Open the dashboard and point out revenue, category, monthly, and top-product results.
3. Sign in to `/panel/mongodb/`.
4. Add a temporary product, update it, and delete it.
5. View records and run the order-amount or repeat-customer query.

Do not show `.env`, the Atlas URI, credentials, or private customer details.
The shopping bag is browser-local; checkout and payments are disabled. If the
live demo fails, explain the intended flow without claiming an operation worked.

## Slide 8 — Takeaways (30 seconds)

Summarize document modeling, CRUD, indexed queries, and aggregation. State that
the records are synthetic and that Spark remains an optional, separate CSV
analysis module rather than an Atlas connector. Invite questions.

## Questions to prepare for

**Why embed order items?** The order is commonly read with its line items, and
the snapshot preserves the product details and price at purchase time.

**Why reference customers?** Customers are managed independently and can have
many orders; a stable ID avoids copying the full customer document into every
order.

**Why use Decimal128?** It represents decimal monetary values without the
binary floating-point rounding behavior of a `double`.

**Which indexes are used?** Unique indexes on product, customer, and order IDs;
regular indexes on product category and order customer/date fields.

**What is an aggregation pipeline?** A sequence of server-side stages. This
project uses stages such as `$unwind`, `$group`, `$lookup`, `$project`, `$sort`,
and `$limit` for its reports.

**Is this a real shop?** No. Data is synthetic, checkout is disabled, and
administrative writes require authentication.

For the detailed presenter checklist and backup commands, see
[`cab303-presentation-guide.md`](cab303-presentation-guide.md).
