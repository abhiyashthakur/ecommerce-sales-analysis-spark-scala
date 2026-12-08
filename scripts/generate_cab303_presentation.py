#!/usr/bin/env python3
"""Generate the CAB303 MongoDB deck from the existing styled PPTX template."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "docs" / "ecommerce-sales-analysis-demo.pptx"
OUTPUT = ROOT / "docs" / "cab303-mongodb-presentation.pptx"

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "dc": "http://purl.org/dc/elements/1.1/",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
}

SLIDE_TEXT = {
    1: {
        "TextBox 6": ["MARKET DAY  /  CAB303"],
        "TextBox 7": ["MongoDB E-Commerce", "Sales Demo"],
        "TextBox 8": ["with MongoDB Atlas and Scala"],
        "TextBox 9": ["A live demo of e-commerce CRUD, MongoDB queries, and analytics."],
        "TextBox 11": ["LPU  ·  BCA DATA SCIENCE  ·  SEM 3  ·  CAB303  ·  2025"],
        "TextBox 12": ["Created by Abhiyash Thakur and Aryan"],
    },
    2: {
        "TextBox 1": ["MARKET DAY  /  MONGODB + SCALA"],
        "TextBox 2": ["ARCHITECTURE"],
        "TextBox 3": ["A live Atlas-backed app"],
        "TextBox 4": ["The website reads from MongoDB; protected CRUD and reports run through a Scala API."],
        "TextBox 6": ["CAB303 MONGODB PROJECT  ·  BCA DATA SCIENCE"],
        "TextBox 7": ["02"],
        "TextBox 9": ["Presenter browser"],
        "TextBox 10": ["HTTPS"],
        "TextBox 12": ["Azure VPS · Nginx"],
        "TextBox 13": ["Live storefront + report"],
        "TextBox 15": ["Private admin panel"],
        "TextBox 16": ["Basic Auth · CRUD / reports"],
        "TextBox 18": ["Scala API + Mongo driver"],
        "TextBox 19": ["CRUD · queries · pipelines"],
        "TextBox 24": ["MongoDB Atlas"],
        "TextBox 25": ["3 collections"],
        "TextBox 27": ["Live catalog + dashboard"],
        "TextBox 28": ["Public reads · private writes"],
        "TextBox 30": ["Live results"],
        "TextBox 31": ["Aggregates + admin records"],
        "TextBox 34": ["Public: catalog + anonymized metrics · private: customer/order data and all writes."],
    },
    3: {
        "TextBox 1": ["MARKET DAY  /  MONGODB + SCALA"],
        "TextBox 2": ["DATA MODEL"],
        "TextBox 3": ["Choose embed or reference by access pattern"],
        "TextBox 4": ["Keep related bounded data together; reference entities that change independently."],
        "TextBox 6": ["CAB303 MONGODB PROJECT  ·  BCA DATA SCIENCE"],
        "TextBox 7": ["03"],
        "TextBox 9": ["3"],
        "TextBox 10": ["collections"],
        "TextBox 12": ["8"],
        "TextBox 13": ["seed orders"],
        "TextBox 15": ["4"],
        "TextBox 16": ["sample products"],
        "TextBox 18": ["2"],
        "TextBox 19": ["document patterns"],
        "TextBox 20": ["Collections and relationships"],
        "TextBox 22": ["products"],
        "TextBox 23": ["product_id · category · Decimal128 price"],
        "TextBox 25": ["customers"],
        "TextBox 26": ["customer_id · embedded address"],
        "TextBox 28": ["orders"],
        "TextBox 29": ["customer_id reference · order date"],
        "TextBox 31": ["items[] embedded"],
        "TextBox 32": ["product reference + purchase-time snapshot"],
        "TextBox 34": ["order snapshot"],
        "TextBox 35": ["name, category, quantity, unit price"],
        "TextBox 37": ["Modeling rules"],
        "TextBox 38": [
            "• Unique application IDs",
            "• Embed bounded/read-together fields",
            "• Reference customers and products",
            "• Preserve purchase-time values",
        ],
        "TextBox 39": ["Synthetic data · currency uses Decimal128 · order_date is a BSON date"],
    },
    4: {
        "TextBox 1": ["MARKET DAY  /  MONGODB + SCALA"],
        "TextBox 2": ["LIVE DATA FLOW"],
        "TextBox 3": ["From Atlas documents to a report"],
        "TextBox 4": ["Scala uses the synchronous driver; Nginx protects private operations."],
        "TextBox 6": ["CAB303 MONGODB PROJECT  ·  BCA DATA SCIENCE"],
        "TextBox 7": ["04"],
        "TextBox 9": ["01"],
        "TextBox 10": ["Connect"],
        "TextBox 11": ["Load MONGODB_URI", "Open collections"],
        "TextBox 14": ["02"],
        "TextBox 15": ["Model"],
        "TextBox 16": ["Embed bounded data", "Reference entities"],
        "TextBox 19": ["03"],
        "TextBox 20": ["Operate"],
        "TextBox 21": ["CRUD + indexed queries", "Validate IDs and amounts"],
        "TextBox 24": ["04"],
        "TextBox 25": ["Aggregate"],
        "TextBox 26": ["$group and $lookup", "Return dashboard metrics"],
        "TextBox 28": ["Public vs private access"],
        "TextBox 29": ["Public: catalog + aggregates; private: customer/order data and writes."],
        "TextBox 31": ["Aggregation Framework"],
        "TextBox 32": ["Revenue · top sellers · monthly sales · customer statistics"],
    },
    5: {
        "TextBox 1": ["MARKET DAY  /  MONGODB + SCALA"],
        "TextBox 2": ["SCALA CODE"],
        "TextBox 3": ["A compact MongoDB aggregation in Scala"],
        "TextBox 4": ["The driver sends a pipeline to MongoDB; results stay structured."],
        "TextBox 6": ["CAB303 MONGODB PROJECT  ·  BCA DATA SCIENCE"],
        "TextBox 7": ["05"],
        "TextBox 9": [
            'val client = MongoClients.create(uri)',
            'val db = client.getDatabase("market_day")',
            'val orders = db.getCollection("orders")',
            'val pipeline = List(',
            '  unwind("$items"),',
            '  group("$items.category",',
            '    sum("$items.quantity"),',
            '    sum("$items.quantity * $items.unit_price"))',
            ')',
            'val result = orders.aggregate(pipeline)',
            '  .into(new ArrayList[Document]())',
            '',
            '// Decimal128 amounts',
            '// embedded order snapshots',
        ],
        "TextBox 10": ["What to point out"],
        "TextBox 13": ["1 · Reference"],
        "TextBox 14": ["IDs link customers and products."],
        "TextBox 17": ["2 · Snapshot"],
        "TextBox 18": ["Order items preserve price at purchase."],
        "TextBox 21": ["3 · Pipeline"],
        "TextBox 22": ["MongoDB calculates totals server-side."],
        "TextBox 23": ["Implementation: src/main/scala/com/example/sales/MongoWebServer.scala"],
    },
    6: {
        "TextBox 1": ["MARKET DAY  /  MONGODB + SCALA"],
        "TextBox 2": ["RESULTS"],
        "TextBox 3": ["What the sample database tells us"],
        "TextBox 4": ["Live dashboard values from the seeded Atlas collections."],
        "TextBox 6": ["CAB303 MONGODB PROJECT  ·  BCA DATA SCIENCE"],
        "TextBox 7": ["06"],
        "TextBox 9": ["$400.00"],
        "TextBox 10": ["total revenue"],
        "TextBox 12": ["8"],
        "TextBox 13": ["sample orders"],
        "TextBox 15": ["4"],
        "TextBox 16": ["products"],
        "TextBox 17": ["Top products by units"],
        "TextBox 18": ["A Fresh Start Notebook"],
        "TextBox 21": ["6 units"],
        "TextBox 22": ["Market Day Canvas Tote"],
        "TextBox 25": ["4 units"],
        "TextBox 26": ["Sunday Ceramic Mug"],
        "TextBox 29": ["3 units"],
        "TextBox 30": ["Little Sunshine Vase"],
        "TextBox 33": ["3 units"],
        "TextBox 35": ["More useful distinctions"],
        "TextBox 36": ["$180.00"],
        "TextBox 37": ["Home · highest category revenue"],
        "TextBox 38": ["3"],
        "TextBox 39": ["repeat customers"],
        "TextBox 40": ["$172.00"],
        "TextBox 41": ["March · best month"],
        "TextBox 42": ["$50.00"],
        "TextBox 43": ["average order value"],
    },
    7: {
        "TextBox 1": ["MARKET DAY  /  MONGODB + SCALA"],
        "TextBox 2": ["LIVE DEMO"],
        "TextBox 3": ["Show the Atlas-backed system"],
        "TextBox 4": ["Use the public dashboard, then sign in to the private CRUD panel."],
        "TextBox 6": ["CAB303 MONGODB PROJECT  ·  BCA DATA SCIENCE"],
        "TextBox 7": ["07"],
        "TextBox 9": ["01"],
        "TextBox 10": ["Open the storefront"],
        "TextBox 11": ["Show the live Atlas catalog and category filter."],
        "TextBox 13": ["02"],
        "TextBox 14": ["Open the dashboard"],
        "TextBox 15": ["Point out revenue, monthly sales, and top products."],
        "TextBox 17": ["03"],
        "TextBox 18": ["Open the admin panel"],
        "TextBox 19": ["Authenticate; add then update/delete a test product."],
        "TextBox 21": ["04"],
        "TextBox 22": ["Run a query"],
        "TextBox 23": ["Show orders above an amount and repeat customers."],
        "TextBox 25": ["Presentation flow"],
        "TextBox 26": [
            "01 Open the public storefront",
            "02 Open the live dashboard",
            "03 Sign in to /panel/mongodb/",
            "04 Add/update/delete a test product",
            "05 Review live report and queries",
            "",
            'CLI fallback: sbt "run mongo report"',
            "Never show the URI or passwords",
        ],
        "TextBox 27": ["Checkout is disabled; use synthetic records only."],
    },
    8: {
        "TextBox 1": ["MARKET DAY  /  MONGODB + SCALA"],
        "TextBox 2": ["TAKEAWAYS"],
        "TextBox 3": ["Model documents. Query clearly. Explain results."],
        "TextBox 4": ["A small, live database project covering the CAB303 fundamentals."],
        "TextBox 6": ["CAB303 MONGODB PROJECT  ·  BCA DATA SCIENCE"],
        "TextBox 7": ["08"],
        "TextBox 10": ["Data modeling"],
        "TextBox 11": ["Embedded snapshots plus references fit the e-commerce domain."],
        "TextBox 14": ["CRUD + indexes"],
        "TextBox 15": ["Unique IDs and query indexes support everyday operations."],
        "TextBox 18": ["Aggregation"],
        "TextBox 19": ["Pipelines calculate revenue and product/customer trends."],
        "TextBox 21": ["Live scope"],
        "TextBox 22": ["Atlas-backed catalog + dashboard · authenticated admin"],
        "TextBox 24": ["Limitations"],
        "TextBox 25": ["Synthetic data · no payments · protected admin"],
        "TextBox 26": ["Thank you  ·  Questions?"],
    },
}

SPEAKER_NOTES = {
    1: (
        "Opening (30 seconds). Introduce the CAB303 e-commerce database project. "
        "Explain that MongoDB Atlas stores products, customers, and orders, while Scala "
        "implements the data access and aggregation. The public website uses synthetic coursework data."
    ),
    2: (
        "Architecture (45 seconds). The browser asks the Scala API for the public catalogue "
        "and anonymized metrics. The API binds only to localhost; Nginx serves HTTPS and "
        "requires Basic Auth for the admin panel and all writes. The Atlas URI stays server-side. "
        "Spark remains a separate optional CSV analysis."
    ),
    3: (
        "Data modeling (60 seconds). Products and customers use stable application IDs. "
        "Orders reference customer_id and product_id, but embed a bounded customer snapshot "
        "and item purchase snapshot. This keeps order history stable if a product changes. "
        "Prices use BSON Decimal128 and dates use BSON Date."
    ),
    4: (
        "Workflow (45 seconds). Describe the path from the environment-provided Atlas URI, "
        "through indexed CRUD/query operations, to server-side aggregation. Public routes "
        "return only catalogue data and aggregate metrics. Customer/order details and mutations "
        "require the protected admin route."
    ),
    5: (
        "Code (60 seconds). Walk through the Scala synchronous MongoDB driver and pipeline. "
        "The pipeline unwinds embedded order items, groups by category, sums units and "
        "line revenue, and returns results from MongoDB. Mention the order snapshot and Decimal128."
    ),
    6: (
        "Results (45 seconds). These are the included synthetic seed records: 4 products, "
        "3 customers, 8 orders, and $400.00 total revenue. A Fresh Start Notebook leads with "
        "6 units; Home has $180 revenue; March is the best month at $172.00. The demo dashboard "
        "is live against Atlas, while the slide numbers describe the deterministic seed dataset."
    ),
    7: (
        "Live demo (2 minutes). Open the homepage and show the Atlas-loaded catalogue. Open "
        "the live dashboard and point out totals and monthly/category results. Then sign in "
        "at /panel/mongodb/ using the existing private panel credentials. Add a temporary product, "
        "update it, delete it, and run a query. Do not display .env, Atlas credentials, private "
        "customer data, or the Basic Auth password. Checkout and payments are disabled."
    ),
    8: (
        "Close (30 seconds). Summarize embedding versus references, CRUD/querying, indexes, "
        "and aggregation. State that records are synthetic, admin access is protected, and "
        "the Spark CSV workflow is separate rather than integrated with Atlas. Invite questions."
    ),
}


def register_xml_namespaces(xml_bytes):
    import io

    for _, (prefix, uri) in ET.iterparse(io.BytesIO(xml_bytes), events=("start-ns",)):
        if prefix:
            ET.register_namespace(prefix, uri)


def rewrite_slide(xml_bytes, slide_number):
    register_xml_namespaces(xml_bytes)
    root = ET.fromstring(xml_bytes)
    replacements = dict(SLIDE_TEXT[slide_number])
    for shape in root.findall(".//p:sp", NS):
        properties = shape.find("./p:nvSpPr/p:cNvPr", NS)
        if properties is None:
            continue
        name = properties.get("name")
        nodes = shape.findall(".//a:t", NS)
        if not nodes:
            continue
        if name not in replacements:
            raise ValueError(f"Unmapped text shape in slide {slide_number}: {name}")
        values = replacements.pop(name)
        if len(values) > len(nodes):
            raise ValueError(f"Too many text runs for slide {slide_number}, {name}")
        for index, node in enumerate(nodes):
            node.text = values[index] if index < len(values) else ""
    if replacements:
        raise ValueError(f"Missing shapes in slide {slide_number}: {sorted(replacements)}")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def rewrite_notes(xml_bytes, slide_number):
    register_xml_namespaces(xml_bytes)
    root = ET.fromstring(xml_bytes)
    nodes = root.findall(".//a:t", NS)
    if not nodes:
        raise ValueError(f"No speaker notes found for slide {slide_number}")
    nodes[-1].text = SPEAKER_NOTES[slide_number]
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def rewrite_core_properties(xml_bytes):
    register_xml_namespaces(xml_bytes)
    root = ET.fromstring(xml_bytes)
    title = root.find("{http://purl.org/dc/elements/1.1/}title")
    subject = root.find("{http://purl.org/dc/elements/1.1/}subject")
    if title is not None:
        title.text = "CAB303 E-Commerce MongoDB Project"
    if subject is not None:
        subject.text = "MongoDB Atlas, Scala, CRUD, querying, aggregation, and indexing"
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def main():
    changed = {}
    with ZipFile(TEMPLATE, "r") as source:
        for slide_number in range(1, 9):
            slide_path = f"ppt/slides/slide{slide_number}.xml"
            note_path = f"ppt/notesSlides/notesSlide{slide_number}.xml"
            changed[slide_path] = rewrite_slide(source.read(slide_path), slide_number)
            changed[note_path] = rewrite_notes(source.read(note_path), slide_number)
        changed["docProps/core.xml"] = rewrite_core_properties(source.read("docProps/core.xml"))

        with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as destination:
            for item in source.infolist():
                destination.writestr(item, changed.get(item.filename, source.read(item.filename)))
    print(f"Created {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
