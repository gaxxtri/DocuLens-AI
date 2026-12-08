from pathlib import Path
import pymupdf as fitz
from utils.validators import validate_pdf_file, validate_output_does_not_overwrite


def compress_pdf(pdf_path: str | Path, output_path: str | Path,
                 image_quality: int = 75) -> dict:
    if not 0 <= image_quality <= 100:
        raise ValueError("Image quality must be between 0 and 100")
    path = validate_pdf_file(pdf_path)
    output = validate_output_does_not_overwrite(output_path, [path])
    output.parent.mkdir(parents=True, exist_ok=True)
    with fitz.open(path) as document:
        if hasattr(document, "rewrite_images"):
            document.rewrite_images(
                dpi_threshold=300,
                dpi_target=150,
                quality=image_quality,
            )
        document.save(output, garbage=4, deflate=True,
                      clean=True, deflate_images=True,
                      deflate_fonts=True)
    original_size = path.stat().st_size
    compressed_size = output.stat().st_size
    return {
        "original_size": original_size,
        "compressed_size": compressed_size,
        "saved_bytes": original_size - compressed_size,
        "compression_percent": round((1 - compressed_size / original_size) * 100, 2)
        if original_size else 0,
        "output": str(output),
    }
