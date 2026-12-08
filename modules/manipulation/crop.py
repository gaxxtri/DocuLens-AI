from pathlib import Path
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
from utils.validators import validate_pdf_file, validate_output_does_not_overwrite
from utils.validators import parse_page_selection


def crop_pdf(pdf_path: str | Path, selection: str, left: float, bottom: float,
             right: float, top: float, output_path: str | Path) -> Path:
    path = validate_pdf_file(pdf_path)
    output_path = validate_output_does_not_overwrite(output_path, [path])
    reader = PdfReader(str(path))
    crop_pages = set(parse_page_selection(selection, len(reader.pages)))
    writer = PdfWriter()
    for index, page in enumerate(reader.pages):
        if index in crop_pages:
            bounds = page.mediabox
            if (
                left < float(bounds.left)
                or bottom < float(bounds.bottom)
                or right > float(bounds.right)
                or top > float(bounds.top)
                or right <= left
                or top <= bottom
            ):
                raise ValueError("Crop rectangle must be inside the page and have positive dimensions")
            page.mediabox = RectangleObject((
                float(left), float(bottom), float(right), float(top)
            ))
        writer.add_page(page)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as handle:
        writer.write(handle)
    return output
