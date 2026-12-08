from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def generate_invoice(output_path: str | Path, invoice: dict) -> Path:
    output = Path(output_path)
    styles = getSampleStyleSheet()
    document = SimpleDocTemplate(str(output), pagesize=letter)
    story = [
        Paragraph("INVOICE", styles["Title"]),
        Spacer(1, 10),
        Paragraph(f"<b>Invoice:</b> {invoice.get('invoice_number', '')}", styles["BodyText"]),
        Paragraph(f"<b>Date:</b> {invoice.get('invoice_date', '')}", styles["BodyText"]),
        Paragraph(f"<b>Seller:</b> {invoice.get('seller', '')}", styles["BodyText"]),
        Paragraph(f"<b>Buyer:</b> {invoice.get('buyer', '')}", styles["BodyText"]),
        Spacer(1, 12),
    ]
    rows = [["Description", "Quantity", "Unit Price", "Amount"]]
    rows.extend(invoice.get("line_items", []))
    table = Table(rows, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    story.append(table)
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"<b>Subtotal:</b> {invoice.get('subtotal', '')}", styles["BodyText"]))
    story.append(Paragraph(f"<b>Tax:</b> {invoice.get('tax', '')}", styles["BodyText"]))
    story.append(Paragraph(f"<b>Total:</b> {invoice.get('total', '')}", styles["BodyText"]))
    document.build(story)
    return output
