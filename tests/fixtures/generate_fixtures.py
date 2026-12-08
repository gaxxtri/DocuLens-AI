from pathlib import Path

import pymupdf as fitz
from PIL import Image, ImageDraw
from PIL import ImageFont
from reportlab.lib.pagesizes import letter, landscape
from reportlab.pdfgen import canvas


FIXTURE_DIR = Path(__file__).resolve().parent


def _draw_table(pdf: canvas.Canvas, x: float = 72, top: float = 570) -> None:
    rows = [
        ["Item", "Quantity", "Price"],
        ["Notebook", "2", "5.00"],
        ["Pen", "3", "1.50"],
    ]
    widths = [180, 90, 90]
    row_height = 24
    for row_index, row in enumerate(rows):
        y_top = top - row_index * row_height
        x_pos = x
        for column_index, value in enumerate(row):
            pdf.rect(x_pos, y_top - row_height, widths[column_index], row_height)
            pdf.drawString(x_pos + 5, y_top - 16, value)
            x_pos += widths[column_index]


def create_feature_pdf(output: Path, image_path: Path) -> None:
    pdf = canvas.Canvas(str(output), pagesize=letter)
    pdf.setTitle("QA Feature Fixture")
    pdf.setAuthor("PDF Platform QA")
    pdf.setSubject("Automated extraction fixture")
    pdf.setCreator("Fixture Generator")
    pdf.bookmarkPage("fixture-start")
    pdf.addOutlineEntry("Fixture Start", "fixture-start", level=0)
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(72, 740, "PDF Intelligence QA Fixture")
    pdf.setFont("Helvetica", 10)
    pdf.drawString(72, 715, "Normal paragraph: sample text for reliable extraction.")
    pdf.drawString(72, 695, "Highlighted target")
    pdf.drawString(72, 675, "A second line confirms word coordinates and page one.")
    _draw_table(pdf)
    pdf.linkURL("https://example.com/qa", (72, 625, 220, 645), relative=0)
    pdf.drawString(72, 633, "External QA link")
    pdf.line(72, 500, 300, 500)
    pdf.rect(72, 450, 80, 35, stroke=1, fill=0)
    pdf.showPage()

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(72, 740, "Second page content")
    pdf.drawString(72, 715, "This page verifies page-wise extraction and selections.")
    pdf.showPage()

    pdf.setPageSize(landscape(letter))
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(72, 540, "Landscape page content")
    pdf.drawString(72, 515, "Page dimensions are landscape on page three.")
    pdf.showPage()

    pdf.drawImage(str(image_path), 72, 600, width=120, height=80)
    pdf.drawString(72, 575, "Embedded image page")
    pdf.save()

    with fitz.open(output) as document:
        page = document[0]
        page.insert_link({
            "kind": fitz.LINK_GOTO,
            "page": 1,
            "from": fitz.Rect(250, 140, 400, 165),
        })
        target = page.search_for("Highlighted target")
        if target:
            highlight = page.add_highlight_annot(target)
            highlight.set_info(title="QA Reviewer", content="Fixture highlight comment")
        note = page.add_text_annot(fitz.Point(350, 200), "Fixture sticky note")
        note.set_info(title="QA Reviewer", content="Fixture annotation comment")
        annotated = output.with_name(output.stem + "_annotated.pdf")
        document.save(annotated)
    annotated.replace(output)


def create_complex_conversion_pdf(output: Path, image_path: Path) -> None:
    pdf = canvas.Canvas(str(output), pagesize=letter)
    pdf.setTitle("DOCX Layout QA Fixture")
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(72, 740, "DOCX Layout QA Heading")
    pdf.setFont("Helvetica", 11)
    pdf.drawString(
        72, 710,
        "A paragraph above two columns, a table, an image, and a page break.",
    )
    pdf.drawString(72, 665, "Left column heading")
    pdf.drawString(72, 645, "Left column paragraph with preserved text.")
    pdf.drawString(330, 665, "Right column heading")
    pdf.drawString(330, 645, "Right column paragraph with separate placement.")
    _draw_table(pdf, x=72, top=590)
    pdf.drawImage(str(image_path), 340, 475, width=120, height=80)
    pdf.drawString(340, 460, "Conversion fixture image")
    pdf.showPage()
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(72, 740, "Second page heading")
    pdf.setFont("Helvetica", 11)
    pdf.drawString(72, 710, "This paragraph follows a physical PDF page break.")
    pdf.save()


def create_invoice_pdf(output: Path) -> None:
    pdf = canvas.Canvas(str(output), pagesize=letter)
    pdf.setTitle("Invoice and Receipt QA Fixture")
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(72, 740, "Invoice")
    lines = [
        "Invoice Number: INV-2048",
        "Invoice Date: 2026-10-12",
        "Due Date: 2026-11-12",
        "Seller: Example Office Supplies",
        "Bill To: Northwind Research",
        "Currency: USD",
        "Subtotal: 125.00",
        "Tax: 25.00",
        "Total: 150.00",
        "Consulting Services | 2 | 50.00 | 100.00",
        "Materials | 1 | 25.00 | 25.00",
    ]
    for index, line in enumerate(lines):
        pdf.drawString(72, 710 - index * 22, line)
    pdf.save()


def create_invoice_variation_pdf(output: Path) -> None:
    pdf = canvas.Canvas(str(output), pagesize=letter)
    lines = [
        "Northshore Analytics Ltd.",
        "INVOICE # AC-458/26",
        "Issue Date: 12 Oct 2025",
        "Due Date: 12 Nov 2025",
        "Bill To:",
        "Northwind Robotics",
        "Currency: EUR",
        "Design review 2 200.00 400.00",
        "Subtotal EUR 400.00",
        "VAT (20%): EUR 80.00",
        "Total Due: EUR 480.00",
    ]
    for index, line in enumerate(lines):
        pdf.drawString(72, 740 - index * 24, line)
    pdf.save()


def create_invoice_unusual_layout_pdf(output: Path) -> None:
    pdf = canvas.Canvas(str(output), pagesize=letter)
    lines = [
        "Oak & Pine Services",
        "Tax Invoice",
        "Invoice No: OP-9901",
        "Date of Issue: 1/9/2026",
        "Billed By: Oak & Pine Services",
        "Subtotal: $1,200.00",
        "Sales Tax (8.25%): $99.00",
        "Amount Payable: $1,299.00",
        "Planning | 2 | $500.00 | $1,000.00",
        "Review | 1 | $200.00 | $200.00",
    ]
    for index, line in enumerate(lines):
        pdf.drawString(72, 740 - index * 24, line)
    pdf.save()


def create_receipt_pdf(output: Path) -> None:
    pdf = canvas.Canvas(str(output), pagesize=letter)
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(72, 740, "Corner Market")
    pdf.setFont("Helvetica", 11)
    receipt = [
        "Date: 2026-10-15",
        "Subtotal: 5.75",
        "Apples 2.50",
        "Bread 3.25",
        "Tax 0.46",
        "Total 6.21",
    ]
    for index, line in enumerate(receipt):
        pdf.drawString(72, 710 - index * 24, line)
    pdf.save()


def create_receipt_variation_pdf(output: Path) -> None:
    pdf = canvas.Canvas(str(output), pagesize=letter)
    lines = [
        "Store: Northside Deli",
        "Date: 18 Oct 2025",
        "2 x Sandwich 6.50",
        "Coffee 3.20",
        "Subtotal: EUR 16.20",
        "VAT 20%: EUR 3.24",
        "Total Due: EUR 19.44",
    ]
    for index, line in enumerate(lines):
        pdf.drawString(72, 740 - index * 24, line)
    pdf.save()


def create_scanned_document_pdf(output: Path, lines: list[str]) -> None:
    image = Image.new("RGB", (1800, 1500), "white")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("arial.ttf", 46)
    except OSError:
        font = ImageFont.load_default(size=46)
    for index, line in enumerate(lines):
        draw.text((70, 50 + index * 100), line, fill="black", font=font)
    image_path = output.with_suffix(".png")
    image.save(image_path)
    pdf = canvas.Canvas(str(output), pagesize=letter)
    pdf.drawImage(str(image_path), 36, 276, width=540, height=450)
    pdf.save()


def create_form_pdf(output: Path) -> None:
    pdf = canvas.Canvas(str(output), pagesize=letter)
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(72, 740, "QA Form")
    pdf.acroForm.textfield(name="customer_name", x=72, y=680, width=250, height=24)
    pdf.acroForm.textfield(name="reference", x=72, y=630, width=250, height=24)
    pdf.save()


def create_scanned_pdf(output: Path, image_path: Path) -> None:
    image = Image.new("RGB", (1800, 900), "white")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("arial.ttf", 82)
    except OSError:
        font = ImageFont.load_default(size=82)
    draw.text((100, 220), "SCANNED QA TEXT 8391", fill="black", font=font)
    draw.text((100, 390), "OCR SAMPLE PAGE", fill="black", font=font)
    image.save(image_path)
    pdf = canvas.Canvas(str(output), pagesize=letter)
    pdf.drawImage(str(image_path), 36, 396, width=540, height=270)
    pdf.save()


def create_handwriting_fixture(output: Path) -> None:
    image = Image.new("RGB", (1800, 260), "white")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoepr.ttf", 92)
    except OSError:
        font = ImageFont.truetype("arial.ttf", 92)
    draw.text((50, 55), "Please send the invoice", fill="#202020", font=font)
    image.save(output)


def generate_fixtures(directory: Path = FIXTURE_DIR) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    image_path = directory / "embedded_fixture.png"
    image = Image.new("RGB", (240, 160), "#2c7fb8")
    ImageDraw.Draw(image).rectangle((30, 30, 210, 130), fill="#fdae61")
    image.save(image_path)
    create_feature_pdf(directory / "feature_fixture.pdf", image_path)
    create_complex_conversion_pdf(directory / "complex_conversion_fixture.pdf", image_path)
    create_invoice_pdf(directory / "invoice_fixture.pdf")
    create_invoice_variation_pdf(directory / "invoice_variation_fixture.pdf")
    create_invoice_unusual_layout_pdf(directory / "invoice_unusual_fixture.pdf")
    create_receipt_pdf(directory / "receipt_fixture.pdf")
    create_receipt_variation_pdf(directory / "receipt_variation_fixture.pdf")
    create_scanned_document_pdf(
        directory / "invoice_scanned_fixture.pdf",
        [
            "INVOICE NO: SCAN-2049",
            "Northwind Repair",
            "Date of Issue: 2026-10-20",
            "Subtotal: $100.00",
            "Tax: $10.00",
            "Total Due: $110.00",
            "Repair | 1 | $100.00 | $100.00",
        ],
    )
    create_scanned_document_pdf(
        directory / "receipt_scanned_fixture.pdf",
        [
            "Harbor Coffee",
            "Date: 2026-10-21",
            "2 x Coffee $3.50",
            "Subtotal: $7.00",
            "Tax: $0.70",
            "Total: $7.70",
        ],
    )
    create_form_pdf(directory / "form_fixture.pdf")
    create_scanned_pdf(directory / "scanned_fixture.pdf", directory / "scanned_fixture.png")
    create_handwriting_fixture(directory / "handwriting_fixture.png")


if __name__ == "__main__":
    generate_fixtures()
