from pathlib import Path
import io
import zipfile
import pymupdf as fitz
from PIL import Image
from utils.validators import validate_pdf_file


def extract_images(pdf_path: str | Path, output_dir: str | Path) -> list[dict]:
    path = validate_pdf_file(pdf_path)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    extracted = []
    with fitz.open(path) as document:
        for page_number, page in enumerate(document, start=1):
            for image_index, image_info in enumerate(page.get_images(full=True), start=1):
                xref = image_info[0]
                image = document.extract_image(xref)
                extension = image["ext"]
                filename = f"page_{page_number}_image_{image_index}.{extension}"
                output = destination / filename
                output.write_bytes(image["image"])
                extracted.append({"page": page_number, "path": str(output), "format": extension})
    return extracted


def zip_extracted_images(images: list[dict], output_path: str | Path) -> Path:
    output = Path(output_path)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for image in images:
            archive.write(image["path"], arcname=Path(image["path"]).name)
    return output
