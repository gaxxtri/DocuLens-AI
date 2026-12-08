from pathlib import Path
import pymupdf as fitz
from utils.validators import validate_pdf_file, parse_page_selection


def pdf_to_images(pdf_path: str | Path, output_dir: str | Path,
                  image_format: str = "png", dpi: int = 150,
                  selection: str | None = None) -> list[Path]:
    path = validate_pdf_file(pdf_path)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    output_format = image_format.lower().lstrip(".")
    if output_format not in ("png", "jpeg", "jpg"):
        raise ValueError("Only PNG and JPEG formats are supported")
    with fitz.open(path) as document:
        indices = (
            parse_page_selection(selection, document.page_count)
            if selection else list(range(document.page_count))
        )
        outputs = []
        matrix = fitz.Matrix(dpi / 72, dpi / 72)
        for index in indices:
            if index < 0 or index >= document.page_count:
                raise ValueError("Page selection contains an invalid page")
            page = document[index]
            pixmap = page.get_pixmap(matrix=matrix, alpha=False)
            output = destination / f"page_{index + 1}.{output_format}"
            pixmap.save(output)
            outputs.append(output)
    return outputs
