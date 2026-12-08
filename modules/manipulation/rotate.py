from pathlib import Path
from pypdf import PdfReader, PdfWriter
from utils.validators import validate_pdf_file, validate_output_does_not_overwrite
from utils.validators import parse_page_selection


def rotate_pages(pdf_path: str | Path, selection: str, degrees: int,
                 output_path: str | Path) -> Path:
    if degrees not in (90, 180, 270):
        raise ValueError("Degrees must be 90, 180, or 270")
    path = validate_pdf_file(pdf_path)
    output_path = validate_output_does_not_overwrite(output_path, [path])
    reader = PdfReader(str(path))
    rotate_pages_set = set(parse_page_selection(selection, len(reader.pages)))
    writer = PdfWriter()
    for index, page in enumerate(reader.pages):
        if index in rotate_pages_set:
            page.rotate(degrees)
        writer.add_page(page)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as handle:
        writer.write(handle)
    return output
