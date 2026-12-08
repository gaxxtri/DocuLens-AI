from pathlib import Path
import pymupdf as fitz
from utils.validators import validate_pdf_file


def extract_bookmarks(pdf_path: str | Path) -> list[dict]:
    path = validate_pdf_file(pdf_path)
    with fitz.open(path) as document:
        return [
            {"level": item[0], "title": item[1], "page": item[2]}
            for item in document.get_toc(simple=True)
        ]
