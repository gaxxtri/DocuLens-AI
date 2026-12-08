from pathlib import Path

from docx import Document
from openpyxl import load_workbook
from pypdf import PdfReader

from modules.conversion.to_csv import tables_to_csv
from modules.conversion.to_docx import pdf_to_docx
from modules.conversion.to_excel import tables_to_excel
from modules.conversion.to_html import pdf_to_html
from modules.conversion.to_images import pdf_to_images
from modules.conversion.to_txt import pdf_to_text
from modules.generation.forms import generate_form
from modules.generation.invoices import generate_invoice
from modules.generation.reports import generate_report


def test_all_conversion_formats(feature_pdf, tmp_path):
    txt = pdf_to_text(feature_pdf, tmp_path / "fixture.txt")
    assert "Normal paragraph: sample text" in txt.read_text(encoding="utf-8")

    docx_path = pdf_to_docx(feature_pdf, tmp_path / "fixture.docx", start_page=0, end_page=1)
    docx_document = Document(docx_path)
    docx_text = "\n".join(paragraph.text for paragraph in docx_document.paragraphs)
    docx_table_text = "\n".join(
        cell.text for table in docx_document.tables for row in table.rows for cell in row.cells
    )
    assert "PDF Intelligence QA Fixture" in docx_text
    assert "Notebook" in docx_table_text
    assert "Pen" in docx_table_text

    excel_path = tables_to_excel(feature_pdf, tmp_path / "tables.xlsx")
    workbook = load_workbook(excel_path, read_only=True, data_only=True)
    assert workbook.sheetnames == ["Table_1_Page_1"]
    assert workbook[workbook.sheetnames[0]]["A2"].value == "Notebook"

    csv_paths = tables_to_csv(feature_pdf, tmp_path / "table.csv")
    assert len(csv_paths) == 1
    assert "Notebook,2,5.00" in csv_paths[0].read_text(encoding="utf-8")

    html = pdf_to_html(feature_pdf, tmp_path / "fixture.html")
    html_content = html.read_text(encoding="utf-8")
    assert "Landscape page content" in html_content
    assert 'src="data:image/svg+xml;base64,' in html_content
    assert "<table" in html_content and "<th>Item</th>" in html_content
    selected_html = pdf_to_html(
        feature_pdf, tmp_path / "selected.html", page_selection="3"
    ).read_text(encoding="utf-8")
    assert "Landscape page content" in selected_html
    assert "PDF Intelligence QA Fixture" not in selected_html

    selected_txt = pdf_to_text(
        feature_pdf, tmp_path / "selected.txt", page_selection="2"
    ).read_text(encoding="utf-8")
    assert "Second page content" in selected_txt
    assert "PDF Intelligence QA Fixture" not in selected_txt

    pngs = pdf_to_images(feature_pdf, tmp_path / "png", "png", selection="1,3")
    jpegs = pdf_to_images(feature_pdf, tmp_path / "jpeg", "jpeg", selection="2")
    assert len(pngs) == 2 and all(path.stat().st_size > 0 for path in pngs)
    assert len(jpegs) == 1 and jpegs[0].suffix == ".jpeg"


def test_docx_preserves_complex_fixture_content_and_usable_structure(
    complex_conversion_pdf, tmp_path
):
    output = pdf_to_docx(
        complex_conversion_pdf, tmp_path / "complex_layout.docx"
    )
    document = Document(output)
    paragraphs = "\n".join(paragraph.text for paragraph in document.paragraphs)
    tables = [
        "\n".join(cell.text for row in table.rows for cell in row.cells)
        for table in document.tables
    ]
    table_content = "\n".join(tables)

    assert "DOCX Layout QA Heading" in paragraphs
    assert "Left column paragraph" in (paragraphs + table_content)
    assert "Right column paragraph" in (paragraphs + table_content)
    assert "Second page heading" in paragraphs
    assert "physical PDF page break" in paragraphs
    assert "Notebook" in table_content and "Pen" in table_content
    assert document.inline_shapes
    assert document.core_properties.title == "complex layout"
    second_page_heading = next(
        paragraph for paragraph in document.paragraphs
        if "Second page heading" in paragraph.text
    )
    assert second_page_heading.paragraph_format.page_break_before
    assert all(
        paragraph.paragraph_format.widow_control
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    )

    selected_output = pdf_to_docx(
        complex_conversion_pdf,
        tmp_path / "selected_page.docx",
        page_selection="2",
    )
    selected_document = Document(selected_output)
    selected_text = "\n".join(
        paragraph.text for paragraph in selected_document.paragraphs
    )
    assert "Second page heading" in selected_text
    assert "DOCX Layout QA Heading" not in selected_text
    assert not any(
        paragraph.paragraph_format.page_break_before
        for paragraph in selected_document.paragraphs
        if paragraph.text.strip()
    )



def test_generated_pdfs_open_and_contain_requested_content(tmp_path):
    report = generate_report(
        tmp_path / "report.pdf",
        "QA Report",
        [{"heading": "Findings", "body": "Measured result"}],
        [["Name", "Value"], ["latency", "42 ms"]],
    )
    report_reader = PdfReader(str(report))
    report_text = "\n".join(page.extract_text() or "" for page in report_reader.pages)
    assert "QA Report" in report_text
    assert "42 ms" in report_text

    invoice = generate_invoice(tmp_path / "invoice.pdf", {
        "invoice_number": "QA-22",
        "invoice_date": "2026-12-01",
        "seller": "Seller",
        "buyer": "Buyer",
        "subtotal": "40",
        "tax": "4",
        "total": "44",
        "line_items": [["Audit", "2", "20", "40"]],
    })
    invoice_text = "\n".join(page.extract_text() or "" for page in PdfReader(str(invoice)).pages)
    assert "QA-22" in invoice_text
    assert "Audit" in invoice_text
    assert "44" in invoice_text

    form = generate_form(tmp_path / "blank_form.pdf", [{"label": "Name"}])
    form_reader = PdfReader(str(form))
    assert len(form_reader.pages) == 1
    assert "field_1" in form_reader.get_fields()


def test_report_repeats_table_headers_and_numbers_every_page(tmp_path):
    rows = [["Field", "Measured value"]]
    rows.extend([[f"Observation {index}", f"Result {index}"] for index in range(1, 90)])
    output = generate_report(
        tmp_path / "multi_page_report.pdf",
        "Multi-page QA report",
        [{"heading": "Results", "body": "Repeated table headers and page footer test."}],
        rows,
        header_text="QA Report Header",
        footer_text="QA Confidential",
        report_date="2026-12-01",
        page_size="a4",
    )
    pages = PdfReader(str(output)).pages
    assert len(pages) > 1
    for page_number, page in enumerate(pages, start=1):
        text = page.extract_text()
        assert "QA Report Header" in text
        assert "QA Confidential" in text
        assert f"Page {page_number}" in text
        assert "Field" in text
