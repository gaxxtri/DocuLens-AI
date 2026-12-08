from pathlib import Path
from pypdf import PdfReader, PdfWriter
from utils.validators import validate_pdf_file


def list_form_fields(pdf_path: str | Path) -> dict:
    path = validate_pdf_file(pdf_path)
    reader = PdfReader(str(path))
    return reader.get_fields() or {}


def fill_form(pdf_path: str | Path, values: dict, output_path: str | Path) -> Path:
    path = validate_pdf_file(pdf_path)
    reader = PdfReader(str(path))
    writer = PdfWriter()
    writer.append(reader)
    try:
        for page in writer.pages:
            writer.update_page_form_field_values(page, values)
    except Exception as exc:
        raise ValueError(f"Unable to fill PDF form fields: {exc}") from exc
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as handle:
        writer.write(handle)
    return output
