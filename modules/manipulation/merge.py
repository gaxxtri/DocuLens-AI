from pathlib import Path
from pypdf import PdfReader, PdfWriter
from utils.validators import validate_pdf_file, validate_output_does_not_overwrite


def merge_pdfs(pdf_paths: list[str | Path], output_path: str | Path) -> Path:
    if not pdf_paths:
        raise ValueError("At least one PDF is required")
    output = Path(output_path)
    output = validate_output_does_not_overwrite(output, pdf_paths)
    output.parent.mkdir(parents=True, exist_ok=True)
    writer = PdfWriter()
    for pdf_path in pdf_paths:
        path = validate_pdf_file(pdf_path)
        reader = PdfReader(str(path))
        if reader.is_encrypted:
            raise ValueError(f"Encrypted PDF cannot be merged without a password: {path.name}")
        for page in reader.pages:
            writer.add_page(page)
    with output.open("wb") as handle:
        writer.write(handle)
    return output
