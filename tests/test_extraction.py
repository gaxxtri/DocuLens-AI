from pathlib import Path
from reportlab.pdfgen import canvas
from modules.extraction.text import extract_text_pages
from modules.extraction.metadata import extract_metadata
from modules.extraction.tables import extract_tables
from modules.extraction.coordinates import extract_text_coordinates
from utils.exceptions import InvalidPDFError


def create_pdf(path: Path) -> None:
    pdf = canvas.Canvas(str(path))
    pdf.drawString(72, 720, "Test document")
    pdf.drawString(72, 700, "Second line")
    pdf.save()


def test_text_and_metadata(tmp_path):
    pdf_path = tmp_path / "sample.pdf"
    create_pdf(pdf_path)
    pages = extract_text_pages(pdf_path)
    assert len(pages) == 1
    assert "Test document" in pages[0]["text"]
    metadata = extract_metadata(pdf_path)
    assert metadata["page_count"] == 1


def test_invalid_pdf(tmp_path):
    bad = tmp_path / "bad.pdf"
    bad.write_text("not a pdf")
    try:
        extract_text_pages(bad)
        assert False
    except InvalidPDFError:
        assert True


def test_coordinates(tmp_path):
    pdf_path = tmp_path / "coordinates.pdf"
    create_pdf(pdf_path)
    frame = extract_text_coordinates(pdf_path)
    assert not frame.empty
    assert {"page", "text", "x0", "y0", "x1", "y1"} <= set(frame.columns)
