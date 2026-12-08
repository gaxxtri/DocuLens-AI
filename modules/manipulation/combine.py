from pathlib import Path

from pypdf import PdfReader, PdfWriter

from utils.validators import (
    parse_page_selection,
    validate_output_does_not_overwrite,
    validate_pdf_file,
)


def combine_selected_pages(
    documents: list[tuple[str | Path, str]],
    output_path: str | Path,
) -> Path:
    if not documents:
        raise ValueError("Select at least one PDF document")
    output_path = validate_output_does_not_overwrite(
        output_path, [pdf_path for pdf_path, _ in documents]
    )
    writer = PdfWriter()
    for pdf_path, page_selection in documents:
        path = validate_pdf_file(pdf_path)
        reader = PdfReader(str(path))
        if reader.is_encrypted:
            raise ValueError(f"Encrypted PDF cannot be combined: {path.name}")
        selected_pages = parse_page_selection(page_selection, len(reader.pages))
        for page_number in selected_pages:
            writer.add_page(reader.pages[page_number])
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as handle:
        writer.write(handle)
    return output
