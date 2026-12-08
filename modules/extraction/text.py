from pathlib import Path
import pymupdf as fitz
from utils.validators import validate_pdf_file
from utils.exceptions import InvalidPDFError


def extract_text_pages(pdf_path: str | Path) -> list[dict]:
    path = validate_pdf_file(pdf_path)
    results = []
    with fitz.open(path) as document:
        if document.is_encrypted:
            if not document.authenticate(""):
                raise InvalidPDFError("Encrypted PDF requires a password")
        for index, page in enumerate(document):
            results.append({"page": index + 1, "text": page.get_text("text")})
    return results


def extract_text(pdf_path: str | Path) -> str:
    return "\n\n".join(
        f"--- Page {item['page']} ---\n{item['text']}"
        for item in extract_text_pages(pdf_path)
    )


def extract_multiple_text(pdf_paths: list[str | Path]) -> dict[str, list[dict]]:
    if not pdf_paths:
        raise ValueError("At least one PDF is required")
    return {Path(pdf_path).name: extract_text_pages(pdf_path) for pdf_path in pdf_paths}


def export_text(pdf_path: str | Path, output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(extract_text(pdf_path), encoding="utf-8")
    return output
