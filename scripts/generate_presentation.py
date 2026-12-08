#!/usr/bin/env python3
"""Generate the classroom presentation for the Spark + Scala project."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "ecommerce-sales-analysis-demo.pptx"

SW, SH = 13.333, 7.5
INK = "24342A"
GREEN = "314B3B"
MINT = "E9EEE6"
ORANGE = "E68A5D"
CREAM = "F7F6F2"
PAPER = "FFFEFA"
MUTED = "72796F"
LINE = "E5E5DC"
PALE_ORANGE = "F7E9DE"
DARK = "1D2922"
WHITE = "FFFFFF"
FONT = "Aptos"
SERIF = "Georgia"
MONO = "Cascadia Code"


def rgb(value):
    return RGBColor.from_string(value)


def add_box(slide, x, y, w, h, fill, radius=False, line=None, transparency=0):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.fill.transparency = transparency
    if line:
        shape.line.color.rgb = rgb(line)
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    if radius:
        shape.adjustments[0] = 0.12
    return shape


def add_circle(slide, x, y, size, fill, transparency=0):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(size), Inches(size)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.fill.transparency = transparency
    shape.line.fill.background()
    return shape


def add_text(
    slide,
    text,
    x,
    y,
    w,
    h,
    size=16,
    color=INK,
    bold=False,
    font=FONT,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.MIDDLE,
    margin=0,
    italic=False,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign
    for index, value in enumerate(text.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_after = Pt(0)
        run = paragraph.add_run()
        run.text = value
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = rgb(color)
    return box


def add_line(slide, x1, y1, x2, y2, color=LINE, width=1.2, arrow=False):
    connector = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT,
        Inches(x1),
        Inches(y1),
        Inches(x2),
        Inches(y2),
    )
    connector.line.color.rgb = rgb(color)
    connector.line.width = Pt(width)
    if arrow:
        connector.line.end_arrowhead = True
    return connector


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def base_slide(prs, section, number, title, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(CREAM)
    add_text(slide, "MARKET DAY  /  SPARK + SCALA", 0.63, 0.30, 5.2, 0.25,
             size=9, color=GREEN, bold=True)
    add_text(slide, section.upper(), 10.1, 0.30, 2.6, 0.25,
             size=9, color=MUTED, bold=True, align=PP_ALIGN.RIGHT)
    add_text(slide, title, 0.63, 0.77, 12.0, 0.58,
             size=30, color=INK, font=SERIF)
    if subtitle:
        add_text(slide, subtitle, 0.66, 1.39, 12.0, 0.36,
                 size=12, color=MUTED)
    add_line(slide, 0.63, 7.05, 12.7, 7.05, LINE, 0.8)
    add_text(slide, "E-COMMERCE SALES ANALYSIS  ·  BCA DATA SCIENCE", 0.65, 7.12, 8, 0.18,
             size=8, color=MUTED)
    add_text(slide, f"{number:02d}", 12.0, 7.1, 0.62, 0.2,
             size=9, color=GREEN, bold=True, align=PP_ALIGN.RIGHT)
    return slide


def add_card(slide, x, y, w, h, title, body, accent=GREEN):
    add_box(slide, x, y, w, h, PAPER, radius=True, line=LINE)
    add_box(slide, x, y, 0.07, h, accent)
    add_text(slide, title, x + 0.22, y + 0.18, w - 0.42, 0.34,
             size=14, color=INK, bold=True)
    add_text(slide, body, x + 0.22, y + 0.60, w - 0.42, h - 0.76,
             size=11, color=MUTED, valign=MSO_ANCHOR.TOP)


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    prs.core_properties.title = "E-Commerce Sales Analysis with Apache Spark and Scala"
    prs.core_properties.subject = (
        "BCA Data Science CA-3, 3rd semester, Lovely Professional University"
    )
    prs.core_properties.author = "Abhiyash Thakur and Aryan"
    prs.core_properties.keywords = "Apache Spark, Scala, DataFrames, Spark SQL, e-commerce"

    # 1. Title
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(CREAM)
    add_box(slide, 8.52, 0, 4.80, 7.5, GREEN)
    add_circle(slide, 9.10, 0.80, 3.35, ORANGE, 0)
    add_circle(slide, 10.35, 2.14, 2.38, "E9B17F", 0)
    add_circle(slide, 8.93, 4.26, 3.20, "657A64", 0)
    add_circle(slide, 10.80, 5.00, 1.27, "D5C9AE", 0)
    add_text(slide, "MARKET DAY  /  CLASS PROJECT", 0.82, 0.71, 5.5, 0.28,
             size=10, color=GREEN, bold=True)
    add_text(slide, "E-Commerce Sales\nAnalysis", 0.82, 1.68, 7.2, 1.65,
             size=38, color=INK, font=SERIF, valign=MSO_ANCHOR.TOP)
    add_text(slide, "with Apache Spark and Scala", 0.85, 3.53, 6.7, 0.48,
             size=20, color=GREEN, italic=True, font=SERIF)
    add_text(slide, "A practical walkthrough from raw order data to sales insights.",
             0.85, 4.35, 6.8, 0.70, size=14, color=MUTED)
    add_box(slide, 0.85, 5.55, 4.35, 0.48, PALE_ORANGE, radius=True)
    add_text(slide, "LPU  ·  BCA DATA SCIENCE  ·  SEM 3  ·  CA-3  ·  2025",
             1.02, 5.64, 3.95, 0.23, size=8, color=GREEN, bold=True)
    add_text(slide, "Group members: Abhiyash Thakur (Roll No. 38) · Aryan (Roll No. 23)",
             0.85, 6.32, 7.25, 0.42, size=10, color=MUTED)
    add_notes(slide, "Opening: Introduce the project as a classroom demonstration of using Scala and Apache Spark to analyze a small e-commerce sales dataset. Explain that the presentation includes a separate storefront and a Spark batch analysis.")

    # 2. System architecture
    slide = base_slide(
        prs, "Architecture", 2, "Two demos, one project",
        "The storefront is static; the sales analysis runs separately on Spark."
    )
    # Browser entry points
    add_box(slide, 0.72, 2.05, 2.08, 0.92, PAPER, radius=True, line=LINE)
    add_text(slide, "Presenter browser", 0.89, 2.22, 1.74, 0.26,
             size=14, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "HTTPS", 0.89, 2.57, 1.74, 0.18,
             size=10, color=MUTED, align=PP_ALIGN.CENTER)
    # Nginx
    add_box(slide, 3.43, 2.05, 2.15, 0.92, MINT, radius=True)
    add_text(slide, "Azure VPS · Nginx", 3.58, 2.22, 1.84, 0.26,
             size=14, color=GREEN, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Static shop + HTTPS", 3.58, 2.57, 1.84, 0.18,
             size=10, color=MUTED, align=PP_ALIGN.CENTER)
    # Private panel/backend
    add_box(slide, 6.22, 2.05, 2.36, 0.92, PALE_ORANGE, radius=True)
    add_text(slide, "Private demo panel", 6.37, 2.22, 2.06, 0.26,
             size=14, color=INK, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Auth · fixed run action", 6.37, 2.57, 2.06, 0.18,
             size=10, color=MUTED, align=PP_ALIGN.CENTER)
    # Spark processing
    add_box(slide, 9.25, 2.05, 3.20, 0.92, GREEN, radius=True)
    add_text(slide, "Scala app + Apache Spark", 9.43, 2.22, 2.84, 0.26,
             size=14, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "DataFrames + Spark SQL", 9.43, 2.57, 2.84, 0.18,
             size=10, color="DDE6DC", align=PP_ALIGN.CENTER)
    add_line(slide, 2.82, 2.52, 3.38, 2.52, ORANGE, 2.2, True)
    add_line(slide, 5.61, 2.52, 6.16, 2.52, ORANGE, 2.2, True)
    add_line(slide, 8.62, 2.52, 9.18, 2.52, ORANGE, 2.2, True)
    # Data inputs/results row
    add_box(slide, 3.53, 4.02, 2.08, 0.92, PAPER, radius=True, line=LINE)
    add_text(slide, "Storefront files", 3.70, 4.19, 1.75, 0.25,
             size=13, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "HTML · CSS · JS", 3.70, 4.53, 1.75, 0.18,
             size=10, color=MUTED, align=PP_ALIGN.CENTER)
    add_box(slide, 6.40, 4.02, 2.16, 0.92, PAPER, radius=True, line=LINE)
    add_text(slide, "sales_data.csv", 6.55, 4.19, 1.86, 0.25,
             size=13, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "300 synthetic orders", 6.55, 4.53, 1.86, 0.18,
             size=10, color=MUTED, align=PP_ALIGN.CENTER)
    add_box(slide, 9.53, 4.02, 2.64, 0.92, PAPER, radius=True, line=LINE)
    add_text(slide, "Insights + tables", 9.70, 4.19, 2.30, 0.25,
             size=13, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Shown in panel / terminal", 9.70, 4.53, 2.30, 0.18,
             size=10, color=MUTED, align=PP_ALIGN.CENTER)
    add_line(slide, 7.48, 3.00, 7.48, 3.94, GREEN, 1.5, True)
    add_line(slide, 10.86, 3.00, 10.86, 3.94, GREEN, 1.5, True)
    add_text(slide, "Important: the storefront does not send its cart or customer data to Spark.",
             2.1, 5.55, 9.2, 0.42, size=13, color=GREEN, bold=True,
             align=PP_ALIGN.CENTER)
    add_notes(slide, "Explain the separation clearly. Nginx serves the storefront and the password-protected panel. The panel asks a localhost-only backend to launch one fixed Spark analysis. The Scala job reads the checked-in CSV; it is not connected to the shopping cart and runs in local mode on the VM.")

    # 3. Dataset
    slide = base_slide(
        prs, "Data", 3, "Start with a small, well-defined dataset",
        "A deterministic teaching dataset makes every result reproducible."
    )
    metric_data = [
        ("300", "order rows", GREEN),
        ("9", "columns", ORANGE),
        ("12", "months · 2024", GREEN),
        ("15", "products", ORANGE),
    ]
    for idx, (value, label, accent) in enumerate(metric_data):
        x = 0.70 + idx * 3.12
        add_box(slide, x, 2.02, 2.80, 1.18, PAPER, radius=True, line=LINE)
        add_text(slide, value, x + 0.18, 2.18, 2.44, 0.48,
                 size=27, color=accent, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, label, x + 0.18, 2.72, 2.44, 0.23,
                 size=11, color=MUTED, align=PP_ALIGN.CENTER)
    add_text(slide, "The analysis fields", 0.78, 3.67, 4.2, 0.33,
             size=17, color=INK, bold=True)
    fields = [
        ("OrderID", "unique order identifier"),
        ("OrderDate", "parsed into a Spark date"),
        ("ProductName / Category", "grouping dimensions"),
        ("Quantity / UnitPrice / Revenue", "typed numeric measures"),
        ("CustomerID / City", "customer and location fields"),
    ]
    for index, (field, description) in enumerate(fields):
        y = 4.15 + index * 0.43
        add_circle(slide, 0.82, y + 0.08, 0.10, ORANGE)
        add_text(slide, field, 1.04, y, 3.18, 0.25,
                 size=11, color=GREEN, bold=True)
        add_text(slide, description, 4.20, y, 4.3, 0.25,
                 size=11, color=MUTED)
    add_box(slide, 9.12, 3.72, 3.32, 1.90, MINT, radius=True)
    add_text(slide, "Data-quality checks", 9.42, 3.98, 2.72, 0.30,
             size=15, color=GREEN, bold=True)
    add_text(slide, "• Explicit schema at read time\n• Parse dates; filter invalid rows\n• Quantity must be positive\n• Price and revenue cannot be negative",
             9.42, 4.42, 2.76, 1.05, size=11, color=INK, valign=MSO_ANCHOR.TOP)
    add_text(slide, "Synthetic data · one order line per order · revenue = quantity × unit price",
             1.02, 6.25, 11.1, 0.34, size=12, color=MUTED, italic=True,
             align=PP_ALIGN.CENTER)
    add_notes(slide, "The CSV has 300 fictional 2024 order lines, one line per unique order, and nine columns. The schema gives Spark explicit types; dates are parsed and invalid measures filtered. Emphasize that the synthetic data is for coursework, not real company data.")

    # 4. Workflow
    slide = base_slide(
        prs, "Spark workflow", 4, "How the analysis flows",
        "Scala coordinates the job; Spark executes distributed-style DataFrame operations locally."
    )
    steps = [
        ("01", "Read", "Headered CSV\nExplicit schema", GREEN),
        ("02", "Prepare", "Parse dates\nFilter invalid rows", ORANGE),
        ("03", "Transform", "Group and aggregate\nProduct / city / category", GREEN),
        ("04", "Act", "count · first · show\nSpark computes results", ORANGE),
    ]
    x_positions = [0.72, 3.90, 7.08, 10.26]
    for idx, (number, title, desc, accent) in enumerate(steps):
        x = x_positions[idx]
        add_box(slide, x, 2.35, 2.38, 1.76, PAPER, radius=True, line=LINE)
        add_text(slide, number, x + 0.20, 2.56, 0.52, 0.27,
                 size=12, color=accent, bold=True)
        add_text(slide, title, x + 0.20, 2.98, 1.96, 0.33,
                 size=17, color=INK, bold=True)
        add_text(slide, desc, x + 0.20, 3.42, 1.97, 0.48,
                 size=10, color=MUTED, valign=MSO_ANCHOR.TOP)
        if idx < 3:
            add_line(slide, x + 2.43, 3.23, x + 3.06, 3.23, ORANGE, 2, True)
    add_box(slide, 1.02, 4.85, 5.20, 1.12, MINT, radius=True)
    add_text(slide, "Transformations are lazy", 1.32, 5.04, 4.56, 0.28,
             size=15, color=GREEN, bold=True)
    add_text(slide, "Spark builds a plan; it runs when an action requests results.",
             1.32, 5.44, 4.56, 0.26, size=11, color=MUTED)
    add_box(slide, 7.04, 4.85, 5.20, 1.12, PALE_ORANGE, radius=True)
    add_text(slide, "DataFrame API + Spark SQL", 7.34, 5.04, 4.56, 0.28,
             size=15, color=INK, bold=True)
    add_text(slide, "Rank products with groupBy; query monthly revenue in SQL.",
             7.34, 5.44, 4.56, 0.26, size=11, color=MUTED)
    add_notes(slide, "Walk from reading through filtering to aggregations. Explain lazy evaluation: transformations describe the work; actions such as count(), first(), and show() cause execution. The code uses DataFrame groupBy aggregations and a temporary view queried with Spark SQL.")

    # 5. Code
    slide = base_slide(
        prs, "Scala code", 5, "A compact example of Spark in Scala",
        "The same prepared DataFrame feeds both aggregations and SQL."
    )
    add_box(slide, 0.78, 2.05, 7.50, 3.92, DARK, radius=True)
    code = (
        "val productSales = sales.groupBy(\"ProductName\")\n"
        "  .agg(\n"
        "    sum(\"Quantity\").as(\"UnitsSold\"),\n"
        "    sum(\"Revenue\").as(\"ProductRevenue\")\n"
        "  )\n"
        "\n"
        "sales.createOrReplaceTempView(\"sales\")\n"
        "spark.sql(\"\"\"\n"
        "  SELECT date_format(OrderDate, 'yyyy-MM') AS Month,\n"
        "         SUM(Revenue) AS TotalRevenue\n"
        "  FROM sales\n"
        "  GROUP BY date_format(OrderDate, 'yyyy-MM')\n"
        "  ORDER BY Month\n"
        "\"\"\")"
    )
    add_text(slide, code, 1.10, 2.35, 6.85, 3.35,
             size=12, color="E7EDE5", font=MONO, valign=MSO_ANCHOR.TOP)
    add_text(slide, "What to point out", 8.82, 2.22, 3.7, 0.36,
             size=16, color=INK, bold=True)
    add_card(slide, 8.82, 2.80, 3.72, 0.86,
             "1 · Grouping", "Product name is the grouping key.", GREEN)
    add_card(slide, 8.82, 3.86, 3.72, 0.86,
             "2 · Aggregation", "Sum units and revenue per product.", ORANGE)
    add_card(slide, 8.82, 4.92, 3.72, 0.86,
             "3 · SQL", "A temporary view enables monthly SQL.", GREEN)
    add_text(slide, "The full implementation lives in src/main/scala/com/example/sales/Main.scala",
             0.92, 6.28, 11.7, 0.30, size=10, color=MUTED, italic=True)
    add_notes(slide, "Show how groupBy and agg calculate units and revenue by product. The temporary view lets the monthly trend use readable SQL over the same DataFrame. The slide is an excerpt; the source file contains the schema, checks, and remaining summaries.")

    # 6. Results
    slide = base_slide(
        prs, "Results", 6, "What the sample data tells us",
        "The headline numbers below were produced by the Spark run."
    )
    metrics = [
        ("$23,632.50", "total revenue", GREEN),
        ("300", "distinct orders", ORANGE),
        ("$78.78", "average / order", GREEN),
    ]
    for idx, (value, label, accent) in enumerate(metrics):
        x = 0.74 + idx * 4.12
        add_box(slide, x, 2.00, 3.76, 1.03, PAPER, radius=True, line=LINE)
        add_text(slide, value, x + 0.20, 2.13, 3.36, 0.40,
                 size=24, color=accent, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, label, x + 0.20, 2.60, 3.36, 0.20,
                 size=10, color=MUTED, align=PP_ALIGN.CENTER)
    add_text(slide, "Top products by revenue", 0.86, 3.47, 5.4, 0.30,
             size=16, color=INK, bold=True)
    bars = [
        ("Running Shoes", 3996.00, "$3,996"),
        ("Bluetooth Headphones", 3289.53, "$3,290"),
        ("Smart Watch", 2639.78, "$2,640"),
        ("Denim Jeans", 2574.00, "$2,574"),
    ]
    max_value = bars[0][1]
    for idx, (name, value, label) in enumerate(bars):
        y = 4.02 + idx * 0.48
        add_text(slide, name, 0.90, y, 1.78, 0.23, size=10, color=INK)
        bar_width = value / max_value * 3.18
        add_box(slide, 2.77, y + 0.02, 3.35, 0.18, LINE, radius=True)
        add_box(slide, 2.77, y + 0.02, bar_width, 0.18,
                ORANGE if idx == 0 else GREEN, radius=True)
        add_text(slide, label, 6.20, y, 0.82, 0.23, size=10, color=INK, bold=True)
    add_box(slide, 7.67, 3.52, 4.72, 2.63, MINT, radius=True)
    add_text(slide, "More useful distinctions", 8.00, 3.82, 4.04, 0.32,
             size=16, color=GREEN, bold=True)
    highlights = [
        ("55 units", "Wireless Mouse · most units sold"),
        ("$8,983.10", "Electronics · top category"),
        ("$3,904.22", "Ahmedabad · top city"),
        ("$2,625.19", "October 2024 · top month"),
    ]
    for idx, (value, label) in enumerate(highlights):
        y = 4.36 + idx * 0.42
        add_text(slide, value, 8.02, y, 1.06, 0.24,
                 size=10, color=ORANGE, bold=True)
        add_text(slide, label, 9.10, y, 2.95, 0.24,
                 size=10, color=INK)
    add_notes(slide, "State that total revenue is $23,632.50 over 300 distinct orders, averaging $78.78 per order. Distinguish unit leader Wireless Mouse from revenue leader Running Shoes. The figures come from the supplied synthetic dataset.")

    # 7. Live demo
    slide = base_slide(
        prs, "Live demo", 7, "Show the system working",
        "Run the Spark batch job on the Azure VM; use the browser panel or SSH."
    )
    demo_steps = [
        ("01", "Open the storefront", "Browse products; show search and category filters."),
        ("02", "Open the private panel", "Sign in with your privately stored panel credentials."),
        ("03", "Run the analysis", "Click “Run analysis”; follow Spark output in the browser."),
        ("04", "Explain the result", "Point out 300 records and the revenue/product summaries."),
    ]
    for idx, (number, title, body) in enumerate(demo_steps):
        y = 2.02 + idx * 0.83
        add_circle(slide, 0.91, y + 0.06, 0.45, ORANGE if idx == 2 else GREEN)
        add_text(slide, number, 0.92, y + 0.14, 0.43, 0.16,
                 size=10, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, title, 1.62, y, 3.68, 0.28,
                 size=14, color=INK, bold=True)
        add_text(slide, body, 1.62, y + 0.34, 6.1, 0.30,
                 size=10, color=MUTED)
    add_box(slide, 8.25, 2.12, 4.20, 3.95, DARK, radius=True)
    add_text(slide, "SSH fallback", 8.59, 2.48, 3.50, 0.32,
             size=16, color=WHITE, bold=True)
    ssh_code = (
        "ssh -i <private-key-path> \\\n"
        "  arya@<VM-IP>\n"
        "\n"
        "cd ~/ecommerce-sales-analysis-\n"
        "  spark-scala\n"
        "\n"
        "SPARK_LOCAL_IP=127.0.0.1 \\\n"
        "  sbt run"
    )
    add_text(slide, ssh_code, 8.59, 2.98, 3.48, 2.62,
             size=11, color="E7EDE5", font=MONO, valign=MSO_ANCHOR.TOP)
    add_text(slide, "Never put private keys or panel passwords in slides.",
             0.94, 6.15, 11.4, 0.30, size=11, color=GREEN, bold=True)
    add_notes(slide, "Live demo: briefly visit the HTTPS storefront, then open https://marketday-store.centralindia.cloudapp.azure.com/panel/ and authenticate using credentials saved privately—not credentials printed or embedded in this deck. Click Run analysis and show the Spark output. If the panel is unavailable, SSH with the private key from your laptop and run the command shown. Do not expose port 4040 or paste secrets. Allow time for the first run to compile and resolve dependencies.")

    # 8. Wrap-up
    slide = base_slide(
        prs, "Takeaways", 8, "From rows to repeatable insights",
        "A small project, using a workflow that scales to bigger datasets."
    )
    add_card(slide, 0.80, 2.10, 3.70, 1.42,
             "Structured input", "An explicit schema and validation make CSV data usable.", GREEN)
    add_card(slide, 4.82, 2.10, 3.70, 1.42,
             "Spark analysis", "DataFrames and SQL summarize product and time trends.", ORANGE)
    add_card(slide, 8.84, 2.10, 3.70, 1.42,
             "Clear outputs", "The run produces consistent totals and ranked results.", GREEN)
    add_box(slide, 0.80, 4.02, 7.22, 1.58, PAPER, radius=True, line=LINE)
    add_text(slide, "Current scope", 1.10, 4.30, 2.3, 0.28,
             size=15, color=INK, bold=True)
    add_text(slide, "Synthetic sample · local Spark mode · static storefront · demo-only cart",
             1.10, 4.76, 6.42, 0.54, size=11, color=MUTED)
    add_box(slide, 8.35, 4.02, 4.18, 1.58, PALE_ORANGE, radius=True)
    add_text(slide, "Next steps", 8.66, 4.30, 3.5, 0.28,
             size=15, color=INK, bold=True)
    add_text(slide, "Multi-line orders · charts · Parquet · forecasting",
             8.66, 4.76, 3.46, 0.54, size=11, color=MUTED)
    add_text(slide, "Thank you  ·  Questions?", 2.05, 6.12, 9.20, 0.50,
             size=24, color=GREEN, font=SERIF, align=PP_ALIGN.CENTER)
    add_notes(slide, "Close by summarizing the pipeline and its insights. Be transparent that this is a synthetic, local-mode class demo: the storefront is static and checkout is not real, and the Spark job is a separate batch analysis. Invite questions.")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT)
    print(f"Created {OUTPUT}")
    print(f"Slides: {len(prs.slides)}")


if __name__ == "__main__":
    build_deck()
