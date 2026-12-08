from pathlib import Path
import pymupdf as fitz
from utils.validators import validate_pdf_file


def extract_metadata(pdf_path: str | Path) -> dict:
    path = validate_pdf_file(pdf_path)
    with fitz.open(path) as document:
        metadata = dict(document.metadata or {})
        return {
            "title": metadata.get("title", ""),
            "author": metadata.get("author", ""),
            "subject": metadata.get("subject", ""),
            "creator": metadata.get("creator", ""),
            "producer": metadata.get("producer", ""),
            "creation_date": metadata.get("creationDate", ""),
            "modification_date": metadata.get("modDate", ""),
            "pdf_version": metadata.get("format", ""),
            "page_count": document.page_count,
            "file_size": path.stat().st_size,
            "file_size_mb": round(path.stat().st_size / (1024 * 1024), 3),
        }
