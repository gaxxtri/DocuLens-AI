from pathlib import Path
from modules.extraction.text import extract_text_pages
from modules.ocr.scanned_pdf import detect_scanned_pages
from modules.ocr.printed_text import ocr_pdf
from utils.validators import validate_pdf_file


def ingest_pdf(pdf_path: str | Path, use_ocr_fallback: bool = True) -> list[dict]:
    path = validate_pdf_file(pdf_path)
    pages = extract_text_pages(path)
    if use_ocr_fallback:
        scanned_pages = detect_scanned_pages(path)
        if scanned_pages:
            ocr_results = {item["page"]: item["text"] for item in ocr_pdf(path)}
            pages = [
                {"page": page["page"],
                 "text": ocr_results.get(page["page"], page["text"])
                 if page["page"] in scanned_pages else page["text"]}
                for page in pages
            ]
    return [page for page in pages if page["text"].strip()]
