from pathlib import Path
import pymupdf as fitz
from utils.validators import validate_pdf_file


def detect_scanned_pages(pdf_path: str | Path, text_threshold: int = 40) -> list[int]:
    path = validate_pdf_file(pdf_path)
    scanned = []
    with fitz.open(path) as document:
        for index, page in enumerate(document):
            text = page.get_text("text").strip()
            if len(text) < text_threshold:
                scanned.append(index + 1)
    return scanned
