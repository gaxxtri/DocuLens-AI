from pathlib import Path
from pypdf import PdfReader, PdfWriter
from utils.validators import validate_pdf_file, validate_output_does_not_overwrite
from utils.validators import parse_page_selection


def remove_pages(pdf_path: str | Path, selection: str, output_path: str | Path) -> Path:
    path = validate_pdf_file(pdf_path)
    output_path = validate_output_does_not_overwrite(output_path, [path])
    reader = PdfReader(str(path))
    remove = set(parse_page_selection(selection, len(reader.pages)))
    writer = PdfWriter()
    for page_number, page in enumerate(reader.pages):
        if page_number not in remove:
            writer.add_page(page)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as handle:
        writer.write(handle)
    return output


def reorder_pages(pdf_path: str | Path, order: str, output_path: str | Path) -> Path:
    path = validate_pdf_file(pdf_path)
    output_path = validate_output_does_not_overwrite(output_path, [path])
    reader = PdfReader(str(path))
    new_order = []
    for item in order.split(","):
        item = item.strip()
        if not item:
            continue
        if "-" in item:
            start_text, end_text = item.split("-", 1)
            start, end = int(start_text), int(end_text)
            if start < 1 or end > len(reader.pages) or start > end:
                raise ValueError("Page range is outside the document")
            new_order.extend(range(start - 1, end))
        else:
            page_number = int(item)
            if page_number < 1 or page_number > len(reader.pages):
                raise ValueError("Page number is outside the document")
            new_order.append(page_number - 1)
    if not new_order:
        raise ValueError("No pages selected")
    writer = PdfWriter()
    for page_number in new_order:
        writer.add_page(reader.pages[page_number])
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as handle:
        writer.write(handle)
    return output
