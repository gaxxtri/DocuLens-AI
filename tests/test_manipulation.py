from pathlib import Path
from reportlab.pdfgen import canvas
from modules.manipulation.merge import merge_pdfs
from modules.manipulation.split import split_pdf
from modules.manipulation.rotate import rotate_pages
from modules.manipulation.page_selection import remove_pages
from modules.manipulation.crop import crop_pdf
from pypdf import PdfReader


def create_pdf(path: Path, pages: int = 2) -> None:
    pdf = canvas.Canvas(str(path))
    for index in range(pages):
        pdf.drawString(72, 720, f"Page {index + 1}")
        pdf.showPage()
    pdf.save()


def test_merge_split_rotate_remove(tmp_path):
    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"
    create_pdf(first)
    create_pdf(second, 1)
    merged = tmp_path / "merged.pdf"
    merge_pdfs([first, second], merged)
    assert len(PdfReader(str(merged)).pages) == 3

    split_dir = tmp_path / "split"
    split_files = split_pdf(merged, split_dir)
    assert len(split_files) == 3

    rotated = tmp_path / "rotated.pdf"
    rotate_pages(merged, "1-2", 90, rotated)
    rotated_reader = PdfReader(str(rotated))
    assert len(rotated_reader.pages) == 3
    assert rotated_reader.pages[0].rotation == 90

    removed = tmp_path / "removed.pdf"
    remove_pages(merged, "2", removed)
    assert len(PdfReader(str(removed)).pages) == 2

    cropped = tmp_path / "cropped.pdf"
    crop_pdf(merged, "1", 10, 20, 500, 700, cropped)
    cropped_page = PdfReader(str(cropped)).pages[0]
    assert tuple(float(value) for value in cropped_page.mediabox) == (10, 20, 500, 700)
