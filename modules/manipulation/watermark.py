from pathlib import Path
from io import BytesIO
import pymupdf as fitz
from PIL import Image, ImageDraw, ImageFont
from utils.validators import validate_pdf_file, validate_output_does_not_overwrite
from utils.validators import parse_page_selection


def _watermark_image(text: str, opacity: float, rotation: float) -> tuple[bytes, tuple[int, int]]:
    try:
        font = ImageFont.truetype("arial.ttf", 84)
    except OSError:
        font = ImageFont.load_default(size=84)
    scratch = Image.new("RGBA", (1, 1))
    bounds = ImageDraw.Draw(scratch).textbbox((0, 0), text, font=font)
    width = max(1, bounds[2] - bounds[0])
    height = max(1, bounds[3] - bounds[1])
    layer = Image.new("RGBA", (width + 20, height + 20), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.text((10 - bounds[0], 10 - bounds[1]), text, font=font,
              fill=(179, 179, 179, round(opacity * 255)))
    rotated = layer.rotate(rotation, expand=True, resample=Image.Resampling.BICUBIC)
    output = BytesIO()
    rotated.save(output, format="PNG")
    return output.getvalue(), (rotated.width, rotated.height)


def add_text_watermark(pdf_path: str | Path, text: str, opacity: float,
                       rotation: float, output_path: str | Path,
                       page_selection: str = "1") -> Path:
    if not text.strip():
        raise ValueError("Watermark text cannot be empty")
    if not 0 <= opacity <= 1:
        raise ValueError("Opacity must be between 0 and 1")
    path = validate_pdf_file(pdf_path)
    output = validate_output_does_not_overwrite(output_path, [path])
    png_bytes, pixel_size = _watermark_image(text, opacity, rotation)
    with fitz.open(path) as document:
        page_numbers = set(parse_page_selection(page_selection, document.page_count))
        for index, page in enumerate(document):
            if index not in page_numbers:
                continue
            rect = page.rect
            image_width, image_height = pixel_size
            width = image_width / 2
            height = image_height / 2
            image_rect = fitz.Rect(
                (rect.width - width) / 2,
                (rect.height - height) / 2,
                (rect.width + width) / 2,
                (rect.height + height) / 2,
            )
            page.insert_image(image_rect, stream=png_bytes, overlay=True)
        output.parent.mkdir(parents=True, exist_ok=True)
        document.save(output)
    return output


def add_image_watermark(pdf_path: str | Path, image_path: str | Path,
                        opacity: float, rotation: float,
                        output_path: str | Path,
                        page_selection: str = "1") -> Path:
    if not 0 <= opacity <= 1:
        raise ValueError("Opacity must be between 0 and 1")
    source = validate_pdf_file(pdf_path)
    output = validate_output_does_not_overwrite(output_path, [source])
    watermark_path = Path(image_path)
    if not watermark_path.is_file():
        raise FileNotFoundError(f"Watermark image not found: {watermark_path}")
    with Image.open(watermark_path) as source_image:
        watermark = source_image.convert("RGBA")
    alpha = watermark.getchannel("A").point(lambda value: round(value * opacity))
    watermark.putalpha(alpha)
    watermark = watermark.rotate(rotation, expand=True, resample=Image.Resampling.BICUBIC)
    image_stream = BytesIO()
    watermark.save(image_stream, format="PNG")
    image_bytes = image_stream.getvalue()

    with fitz.open(source) as document:
        selected_pages = set(parse_page_selection(page_selection, document.page_count))
        for index, page in enumerate(document):
            if index not in selected_pages:
                continue
            page_rect = page.rect
            max_width = page_rect.width * 0.35
            max_height = page_rect.height * 0.25
            scale = min(max_width / watermark.width, max_height / watermark.height)
            width = watermark.width * scale
            height = watermark.height * scale
            image_rect = fitz.Rect(
                (page_rect.width - width) / 2,
                (page_rect.height - height) / 2,
                (page_rect.width + width) / 2,
                (page_rect.height + height) / 2,
            )
            page.insert_image(image_rect, stream=image_bytes, overlay=True)
        output.parent.mkdir(parents=True, exist_ok=True)
        document.save(output)
    return output
