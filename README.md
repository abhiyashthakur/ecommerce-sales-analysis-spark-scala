# E-Commerce Sales Analysis using MongoDB, Scala, and Apache Spark

A CAB303 e-commerce coursework project using MongoDB Atlas and Apache Spark
with Scala. MongoDB is the primary database for document modeling, CRUD,
queries, indexes, and aggregations; the existing Spark analysis remains an
optional batch-processing module using its CSV dataset. Both workflows use
Scala, but they currently run separately (Spark does not read from Atlas).
Created collaboratively by Abhiyash Thakur and Aryan.

## Project contents

```text
.env.example                         Safe template; put real Atlas URI in ignored .env
data/sales_data.csv                  300 order records (plus header)
src/main/scala/com/example/sales/Main.scala
src/main/scala/com/example/sales/MongoApp.scala   Atlas CRUD, queries, reports
src/main/scala/com/example/sales/MongoWebServer.scala  Localhost API for live pages
src/main/scala/com/example/sales/PracticalDemos.scala
database/init.js                     Idempotent sample data and indexes
web/panel/mongodb/                   Private authenticated CRUD/report page
build.sbt                             SBT and IntelliJ IDEA import configuration
scripts/generate_dataset.py          Reproducible dataset generator
results/                              Legacy Spark example output and table CSVs
docs/project-report.md               Legacy CAB304 Spark academic report
docs/course-alignment.md             Legacy CAB304 syllabus mapping
docs/cab303-mongodb-project.md       MongoDB setup, schema, operations and pipelines
docs/cab303-mongodb-presentation.pptx CAB303 MongoDB project presentation
docs/cab303-presentation-guide.md    Presenter flow, live demo and viva preparation
scripts/generate_cab303_presentation.py  Rebuild the CAB303 MongoDB presentation
web/mongodb-dashboard.html           Live dashboard page with a sample-data fallback
docs/presentation.md                 Legacy CAB304 Spark presentation content
docs/ecommerce-sales-analysis-demo.pptx  Legacy Spark sales-analysis slides
docs/viva-questions.md               Legacy CAB304 Spark viva questions
docs/architecture.mmd                Editable Mermaid architecture diagram
docs/architecture.svg                Ready-to-insert architecture graphic
deploy/market-day-mongodb-api.service Private API service (localhost only)
deploy/nginx-panel-locations.conf     Authenticated API proxy + read-only public routes
deploy/airflow_sales_dag.py           Optional Airflow 2.x DAG template
```

## Requirements

- JDK 17 (recommended for Spark 3.5.1)
- SBT 1.9.9 or newer
- MongoDB Atlas cluster and `mongosh` for the MongoDB project
- IntelliJ IDEA with the Scala plugin (optional)

Spark 3.5.1 supports Scala 2.12. This project pins Scala 2.12.18 and Spark SQL,
MLlib, and GraphX 3.5.1. A newer Java release may not be supported by this
Spark version.

## MongoDB Atlas project (primary)

Create an Atlas database user with read/write access to `market_day`, allow
your development IP in Atlas Network Access, and copy the cluster connection
URI. Copy the safe template, add your own connection URI in `.env`, then load
it into the current shell:

```bash
test -f .env || cp .env.example .env
# Edit .env and replace placeholders only if it was newly created.
set -a
. ./.env
set +a
```

The real `.env` file is ignored by Git. Never commit it, share it, or put its
contents in browser code.

Seed the included synthetic records only if the three collections are empty,
then run the live database report:

```bash
mongosh "$MONGODB_URI" database/init.js
sbt compile
sbt "run mongo report"
```

Alternatively, seed from the Scala CLI with `sbt "run mongo seed"`; it refuses
to overwrite any existing collection data. The live web API serves public
catalog and anonymized aggregates, while CRUD and customer/order records are
available only at the Basic-Auth-protected `/panel/mongodb/` route. The service
binds to localhost and Nginx proxies the routes; do not expose port 8766.

The application creates required indexes on startup as well. See
[`docs/cab303-mongodb-project.md`](docs/cab303-mongodb-project.md) for Atlas
setup, the embedded/reference schema, all CRUD/query commands, index details,
and aggregation pipeline explanations. Open
[`web/mongodb-dashboard.html`](web/mongodb-dashboard.html) for the sample
report page. It loads current aggregate figures from the server-side API and
shows the included sample snapshot if that API is unavailable. The Atlas URI
and customer names are never sent to the public browser.

### MongoDB commands

```bash
sbt "run mongo add-product P200 Desk_Lamp Home 49.95 12"
sbt "run mongo update-product P200 44.95 8"
sbt "run mongo delete-product P200"
sbt "run mongo add-customer C010 Sam_Lee sam@example.test Bengaluru"
sbt "run mongo add-order O2001 C010 P100 1"
sbt "run mongo view products"
sbt "run mongo orders-above 50"
sbt "run mongo orders-by-customer C001"
sbt "run mongo products-by-category Home"
sbt "run mongo repeat-customers"
sbt "run mongo report"
```

Use underscores instead of spaces in names and categories. MongoDB access is
server-side through the Scala synchronous driver; the storefront and
dashboard call the localhost API through Nginx rather than connecting directly
to Atlas. The private CRUD page is at `/panel/mongodb/`.

## Optional legacy Spark demonstrations

These commands preserve the project's earlier CAB304/Spark practical work.
They read the local CSV, not MongoDB, and can be run independently:

From the project directory, analyze the default CSV:

```bash
sbt run
```

Run the coursework practicals with:

```bash
sbt "run scala-basics"       # Scala values, functions, collections, and control flow
sbt "run word-count"         # RDD transformations, actions, and text output
sbt "run mllib-demo"         # K-means clustering on product sales metrics
sbt "run graphx-demo"        # PageRank on a small synthetic product graph
sbt "run streaming-demo"     # Five-second rate-source Structured Streaming example
sbt "run all-demos"          # Sales analysis plus all practicals
```

The application runs locally by default. To analyze a different compatible
CSV, pass its path after the `sales`, `mllib-demo`, or `all-demos` command, for
example `sbt "run sales /path/to/sales_data.csv"`. SQL shuffle partitions
default to four for this small teaching dataset and can be overridden with
`-Dspark.sql.shuffle.partitions=<count>`.

The application prints schema, sample records, overall KPIs, product rankings,
category and city summaries, and monthly revenue. Spark runs locally by default;
set `-Dspark.master=local[2]` to choose another local worker count.

## Open in IntelliJ IDEA

Choose **Open** and select this folder or its `build.sbt`. Import it as an SBT
project, allow dependency resolution, and run `com.example.sales.Main`. Keep
`data/sales_data.csv` as the working-directory-relative default input, or pass
its path as a program argument, for example `sales /path/to/sales_data.csv`.

## Website demo

The `web/` directory contains a responsive storefront with product search,
category filters, sorting, and a browser-local shopping bag. Product data is
loaded from MongoDB through the API. Checkout is intentionally a demo
interaction only; it does not take payments or save orders from the public
shopping bag.

Live demo: <https://marketday-store.centralindia.cloudapp.azure.com>

Serve it locally with Python:

```bash
python3 -m http.server 8000 --directory web
```

Then open `http://localhost:8000`. The public demo is served by Nginx on an
Azure VPS with a Let's Encrypt certificate and automatic renewal; HTTP
redirects to HTTPS. For a public deployment, allow inbound TCP ports 80
(certificate validation and redirect) and 443 (HTTPS) in the Azure network
rules, and restrict SSH to administrator IPs. Do not expose the Spark
application or MongoDB API port 8766 to the public internet; Nginx proxies
only the public read endpoints and protects administrative routes.

### Private Spark presenter panel

The `/panel/` presenter panel is protected by Nginx HTTP Basic Authentication.
Its Python backend listens only on `127.0.0.1:8765` and can start only the
fixed `sbt run` sales-analysis job; it accepts no shell commands. The panel
displays the job status and output. Create the Nginx password file on the VPS
and keep credentials out of Git and this repository.

## Legacy Spark dataset and example results

The 300 fictional rows cover January-December 2024. Each row represents one
order line; the supplied dataset intentionally has one product line per unique
order so that row count and distinct order count are equal. `Revenue` is
`Quantity * UnitPrice`. Regenerate the same dataset with:

```bash
python3 scripts/generate_dataset.py
```

Regenerate the screenshot-friendly result tables from the CSV with:

```bash
python3 scripts/export_reference_results.py
```

The example result tables in `results/` are computed from the checked-in CSV.
They are included for report/PPT screenshots and can be regenerated by running
the Spark application and exporting the displayed tables if the dataset is
changed.

Regenerate the PowerPoint presentation with:

```bash
python3 -m pip install -r requirements-presentation.txt
python3 scripts/generate_presentation.py
```

## Analysis definitions for the optional Spark module

- **Top-selling products:** ranked by total units (`SUM(Quantity)`).
- **Highest revenue product / product performance:** ranked by `SUM(Revenue)`.
- **Total orders:** distinct `OrderID` count.
- **Average revenue per order:** total revenue divided by distinct orders. With
  the current one-line-per-order dataset, this equals mean row revenue.
- **Monthly sales:** sum of order-line revenue grouped by calendar month.

## Optional Spark demonstrations and limitations

- The RDD word-count example uses a small fixed text sample to demonstrate
  `flatMap`, `filter`, `map`, `reduceByKey`, `count`, `saveAsTextFile`, and
  `collect`. Its output is written to a unique ignored directory under `target/`.
- Structured Streaming reads Spark's synthetic `rate` source, calculates
  five-second event-time windows, checkpoints under `target/checkpoints/`, and
  stops after five seconds. It is not a continuous production stream.
- MLlib applies K-means to standardized product-level units and revenue. The
  resulting cluster numbers are arbitrary model labels, not business-defined
  segments.
- GraphX runs PageRank on a tiny illustrative graph. It does not model real
  customers or provide recommendations.
- `docs/course-alignment.md` maps the project to the CAB304 topics and
  distinguishes runnable demonstrations from deployment and ecosystem notes.
- `deploy/airflow_sales_dag.py` is an optional Airflow 2.x DAG template for
  the fixed local sales command. Airflow is not a project dependency; set
  `SALES_ANALYSIS_PROJECT_DIR` in the scheduler environment before enabling it.
- The static website's sample products and browser-local cart are independent
  of the synthetic CSV and Spark analysis. The storefront and checkout are
  demonstrations only.

## Error handling and data quality

The CSV reader uses an explicit schema and `FAILFAST` for malformed records.
Rows with missing required identifiers/date, nonpositive quantity, negative
price, or negative revenue are filtered; an empty valid dataset is reported as
an error. A non-default input path can be supplied after the command or as the first
argument for backwards compatibility.

## Academic-use note

All sales records and storefront products are synthetic and for coursework
demonstration. The report records Lovely Professional University, 3rd
Semester, Shakshi Garg as the submitted-to faculty member, and 2025 as the BCA
commencement year. Verify any course-specific assessment year or division
format required by your submission template before submitting.
The report explains the generated example outputs; do not present synthetic
records as real company data.

## CAB303 MongoDB presentation

The eight-slide deck includes speaker notes and a live-demo flow. Use
[`docs/cab303-presentation-guide.md`](docs/cab303-presentation-guide.md) for
presenter notes, dashboard steps, and likely viva questions. Regenerate the
deck from the existing styled template with Python's standard library:

```bash
python3 scripts/generate_cab303_presentation.py
```
