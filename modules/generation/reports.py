from pathlib import Path
from datetime import date
from html import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak


def generate_report(output_path: str | Path, title: str, sections: list[dict],
                    table_data: list[list[str]] | None = None,
                    header_text: str = "PDF Intelligence Platform",
                    footer_text: str = "Confidential",
                    report_date: str | None = None,
                    page_size: str = "letter") -> Path:
    if not title.strip():
        raise ValueError("Report title cannot be empty")
    page_sizes = {
        "letter": letter,
        "a4": A4,
        "landscape-letter": landscape(letter),
        "landscape-a4": landscape(A4),
    }
    if page_size.lower() not in page_sizes:
        raise ValueError(f"Unsupported page size: {page_size}")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    document = SimpleDocTemplate(
        str(output),
        pagesize=page_sizes[page_size.lower()],
        rightMargin=54,
        leftMargin=54,
        topMargin=66,
        bottomMargin=54,
        title=title,
        author="PDF Intelligence Platform",
    )
    styles = getSampleStyleSheet()
    styles["BodyText"].leading = 14
    story = [Paragraph(escape(title), styles["Title"]), Spacer(1, 16)]
    for section in sections:
        heading = str(section.get("heading", "")).strip()
        body = str(section.get("body", "")).strip()
        if heading:
            story.append(Paragraph(escape(heading), styles["Heading2"]))
        if body:
            story.append(
                Paragraph(escape(body).replace("\n", "<br/>"), styles["BodyText"])
            )
        story.append(Spacer(1, 10))
    if table_data:
        column_count = len(table_data[0])
        if column_count == 0 or any(len(row) != column_count for row in table_data):
            raise ValueError("Report table rows must have the same non-zero column count")
        wrapped_rows = [
            [Paragraph(escape(str(value)), styles["BodyText"]) for value in row]
            for row in table_data
        ]
        table = Table(wrapped_rows, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e78")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(table)

    issued = report_date or date.today().isoformat()

    def decorate_page(pdf_canvas, doc) -> None:
        pdf_canvas.saveState()
        page_width, page_height = page_sizes[page_size.lower()]
        pdf_canvas.setStrokeColor(colors.HexColor("#c8d2dc"))
        pdf_canvas.setLineWidth(0.6)
        pdf_canvas.line(doc.leftMargin, page_height - 42,
                        page_width - doc.rightMargin, page_height - 42)
        pdf_canvas.setFont("Helvetica-Bold", 8)
        pdf_canvas.setFillColor(colors.HexColor("#1f4e78"))
        pdf_canvas.drawString(doc.leftMargin, page_height - 32, header_text[:120])
        pdf_canvas.setStrokeColor(colors.HexColor("#c8d2dc"))
        pdf_canvas.line(doc.leftMargin, 38, page_width - doc.rightMargin, 38)
        pdf_canvas.setFont("Helvetica", 8)
        pdf_canvas.setFillColor(colors.HexColor("#4b5563"))
        pdf_canvas.drawString(doc.leftMargin, 25, f"{footer_text[:100]} | {issued}")
        pdf_canvas.drawRightString(
            page_width - doc.rightMargin, 25, f"Page {doc.page}"
        )
        pdf_canvas.restoreState()

    document.build(story, onFirstPage=decorate_page, onLaterPages=decorate_page)
    return output
