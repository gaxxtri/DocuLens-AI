from pathlib import Path
from reportlab.pdfgen import canvas
from modules.conversion.to_txt import pdf_to_text
from modules.conversion.to_html import pdf_to_html
from modules.conversion.to_images import pdf_to_images


def test_txt_html_and_images(tmp_path):
    pdf_path = tmp_path / "conversion.pdf"
    pdf = canvas.Canvas(str(pdf_path))
    pdf.drawString(72, 720, "Conversion text")
    pdf.save()
    text_path = tmp_path / "output.txt"
    pdf_to_text(pdf_path, text_path)
    assert "Conversion text" in text_path.read_text()
    html_path = tmp_path / "output.html"
    pdf_to_html(pdf_path, html_path)
    assert "Conversion text" in html_path.read_text()
    images = pdf_to_images(pdf_path, tmp_path / "images", "png")
    assert len(images) == 1
