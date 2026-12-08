from pathlib import Path
from typing import Union

from utils.exceptions import InvalidPDFError


def validate_pdf_file(path: Union[str, Path], require_existing: bool = True) -> Path:
    pdf_path = Path(path)
    if require_existing and not pdf_path.exists():
        raise InvalidPDFError(f"PDF file not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise InvalidPDFError("Only PDF files are supported")
    if require_existing:
        with pdf_path.open("rb") as handle:
            if handle.read(5) != b"%PDF-":
                raise InvalidPDFError("Invalid PDF file signature")
    return pdf_path


def validate_output_does_not_overwrite(output_path: Union[str, Path],
                                      source_paths: list[Union[str, Path]]) -> Path:
    output = Path(output_path).resolve()
    for source_path in source_paths:
        if output == Path(source_path).resolve():
            raise ValueError("Output path must not overwrite an input file")
    return Path(output_path)


def parse_page_selection(selection: str, page_count: int) -> list[int]:
    pages: set[int] = set()
    for item in selection.split(","):
        item = item.strip()
        if not item:
            continue
        if "-" in item:
            start_text, end_text = item.split("-", 1)
            start, end = int(start_text), int(end_text)
            if start < 1 or end > page_count or start > end:
                raise ValueError("Page range is outside the document")
            pages.update(range(start - 1, end))
        else:
            page = int(item)
            if page < 1 or page > page_count:
                raise ValueError("Page number is outside the document")
            pages.add(page - 1)
    if not pages:
        raise ValueError("No pages selected")
    return sorted(pages)
