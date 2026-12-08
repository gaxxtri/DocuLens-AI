from pathlib import Path
from pypdf import PdfReader, PdfWriter
from utils.validators import validate_pdf_file, validate_output_does_not_overwrite
from utils.validators import parse_page_selection


def split_pdf(pdf_path: str | Path, output_dir: str | Path) -> list[Path]:
    path = validate_pdf_file(pdf_path)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    reader = PdfReader(str(path))
    if reader.is_encrypted:
        raise ValueError("Encrypted PDF requires its password before splitting")
    outputs = []
    for page_number, page in enumerate(reader.pages, start=1):
        writer = PdfWriter()
        writer.add_page(page)
        output = destination / f"{path.stem}_page_{page_number}.pdf"
        with output.open("wb") as handle:
            writer.write(handle)
        outputs.append(output)
    return outputs


def extract_selected_pages(pdf_path: str | Path, selection: str, output_path: str | Path) -> Path:
    path = validate_pdf_file(pdf_path)
    output_path = validate_output_does_not_overwrite(output_path, [path])
    reader = PdfReader(str(path))
    pages = parse_page_selection(selection, len(reader.pages))
    writer = PdfWriter()
    for page_number in pages:
        writer.add_page(reader.pages[page_number])
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as handle:
        writer.write(handle)
    return output
