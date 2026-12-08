from pathlib import Path
import shutil
import pymupdf as fitz
import pytesseract
import numpy as np
from PIL import Image
import io
from pytesseract import Output
from config import TESSERACT_CMD
from modules.ocr.preprocessing import preprocess_image
from utils.validators import validate_pdf_file


if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD
elif shutil.which("tesseract") is None:
    windows_tesseract = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
    if windows_tesseract.is_file():
        pytesseract.pytesseract.tesseract_cmd = str(windows_tesseract)


def tesseract_available() -> bool:
    configured = Path(pytesseract.pytesseract.tesseract_cmd)
    return configured.is_file() or shutil.which(str(configured)) is not None


def _recognize_details(image, language: str) -> dict:
    try:
        data = pytesseract.image_to_data(
            image,
            lang=language,
            config="--psm 6",
            output_type=Output.DICT,
        )
    except pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError(
            "Tesseract OCR is not installed or its executable cannot be found. "
            "Install Tesseract or set TESSERACT_CMD to the full executable path."
        ) from exc
    except pytesseract.TesseractError as exc:
        raise RuntimeError(f"Tesseract OCR failed: {exc}") from exc
    lines: dict[tuple[int, int, int], list[str]] = {}
    confidences = []
    for index, raw_word in enumerate(data.get("text", [])):
        word = raw_word.strip()
        if not word:
            continue
        key = (
            int(data["block_num"][index]),
            int(data["par_num"][index]),
            int(data["line_num"][index]),
        )
        lines.setdefault(key, []).append(word)
        try:
            confidence = float(data["conf"][index])
        except (TypeError, ValueError, IndexError):
            continue
        if confidence >= 0:
            confidences.append(confidence)
    return {
        "text": "\n".join(" ".join(words) for words in lines.values()),
        "confidence": round(sum(confidences) / len(confidences), 2)
        if confidences else None,
        "recognized_words": sum(len(words) for words in lines.values()),
    }


def _recognize(image, language: str) -> str:
    return _recognize_details(image, language)["text"]


def ocr_image(image_path: str | Path, language: str = "eng",
              preprocess: bool = True, include_confidence: bool = False) -> str | dict:
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image file not found: {path}")
    with Image.open(path) as image:
        array = np.array(image.convert("RGB"))
    processed = preprocess_image(array) if preprocess else array
    result = _recognize_details(processed, language)
    return result if include_confidence else result["text"]


def ocr_pdf(pdf_path: str | Path, dpi: int = 200,
            language: str = "eng", preprocess: bool = True) -> list[dict]:
    if dpi <= 0:
        raise ValueError("DPI must be a positive number")
    path = validate_pdf_file(pdf_path)
    results = []
    with fitz.open(path) as document:
        matrix = fitz.Matrix(dpi / 72, dpi / 72)
        for page_number, page in enumerate(document, start=1):
            pixmap = page.get_pixmap(matrix=matrix, alpha=False)
            image = Image.open(io.BytesIO(pixmap.tobytes("png"))).convert("RGB")
            array = np.array(image)
            processed = (
                preprocess_image(array, upscale=1.5) if preprocess else array
            )
            result = _recognize_details(processed, language)
            results.append({"page": page_number, **result})
    return results
