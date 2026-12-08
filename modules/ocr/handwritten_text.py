from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pymupdf as fitz
import torch
from PIL import Image

from config import HANDWRITING_MODEL, MODEL_CACHE_DIR
from utils.validators import validate_pdf_file


class HandwritingRecognitionUnavailableError(RuntimeError):
    """Raised when a local handwriting model cannot be loaded."""


def segment_handwriting_lines(
    image: np.ndarray,
    min_line_height: int = 8,
    max_line_gap: int = 18,
    padding: int = 8,
) -> list[np.ndarray]:
    if image is None or image.size == 0:
        raise ValueError("Image cannot be empty")
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY) if image.ndim == 3 else image
    binary = cv2.threshold(
        gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )[1]
    row_ink = np.count_nonzero(binary, axis=1)
    active_rows = np.flatnonzero(row_ink >= max(2, round(gray.shape[1] * 0.0015)))
    if active_rows.size == 0:
        return []

    groups: list[tuple[int, int]] = []
    start = previous = int(active_rows[0])
    for row in active_rows[1:]:
        current = int(row)
        if current - previous > max_line_gap:
            if previous - start + 1 >= min_line_height:
                groups.append((start, previous + 1))
            start = current
        previous = current
    if previous - start + 1 >= min_line_height:
        groups.append((start, previous + 1))

    line_images = []
    image_height, image_width = gray.shape
    for top, bottom in groups:
        top = max(0, top - padding)
        bottom = min(image_height, bottom + padding)
        crop = binary[top:bottom, :]
        columns = np.flatnonzero(np.count_nonzero(crop, axis=0))
        if columns.size == 0:
            continue
        left = max(0, int(columns[0]) - padding)
        right = min(image_width, int(columns[-1]) + padding + 1)
        line_images.append(image[top:bottom, left:right])
    return line_images


class TrOCRHandwritingRecognizer:
    """Local line-level TrOCR recognizer with automatic CPU/GPU selection."""

    def __init__(
        self,
        model_name: str = HANDWRITING_MODEL,
        cache_dir: str | Path | None = None,
        device: str | None = None,
        local_files_only: bool = False,
    ) -> None:
        self.model_name = model_name
        cache_root = Path(cache_dir or MODEL_CACHE_DIR / "handwriting").expanduser()
        self.cache_dir = cache_root.resolve()
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.local_files_only = local_files_only
        self._processor = None
        self._model = None

    def _load(self) -> tuple[Any, Any]:
        if self._processor is None or self._model is None:
            try:
                from transformers import TrOCRProcessor, VisionEncoderDecoderModel

                self.cache_dir.mkdir(parents=True, exist_ok=True)
                self._processor = TrOCRProcessor.from_pretrained(
                    self.model_name,
                    cache_dir=str(self.cache_dir),
                    local_files_only=self.local_files_only,
                )
                self._model = VisionEncoderDecoderModel.from_pretrained(
                    self.model_name,
                    cache_dir=str(self.cache_dir),
                    local_files_only=self.local_files_only,
                    use_safetensors=False,
                )
                self._model.to(self.device)
                self._model.eval()
            except Exception as exc:
                mode_hint = (
                    "The model is not cached; use internet access or run the model "
                    "download command in README.md."
                    if self.local_files_only else
                    "Check internet access and retry; model files are cached locally."
                )
                raise HandwritingRecognitionUnavailableError(
                    f"Unable to load handwriting model '{self.model_name}' on "
                    f"{self.device}. {mode_hint} Cause: {exc}"
                ) from exc
        return self._processor, self._model

    def recognize_line(self, image: Image.Image | np.ndarray) -> str:
        processor, model = self._load()
        if isinstance(image, np.ndarray):
            image = Image.fromarray(image)
        if image.mode != "RGB":
            image = image.convert("RGB")
        inputs = processor(images=image, return_tensors="pt")
        pixel_values = inputs.pixel_values.to(self.device)
        with torch.inference_mode():
            generated_ids = model.generate(pixel_values, max_new_tokens=128)
        return processor.batch_decode(
            generated_ids, skip_special_tokens=True
        )[0].strip()

    def recognize_image(self, image: Image.Image | np.ndarray) -> dict:
        if isinstance(image, Image.Image):
            image = np.array(image.convert("RGB"))
        lines = segment_handwriting_lines(image)
        recognized = [self.recognize_line(line) for line in lines]
        text = "\n".join(text for text in recognized if text)
        warnings = []
        if not lines:
            warnings.append(
                "No handwriting lines were detected; check image quality or enter text manually."
            )
        elif not text:
            warnings.append(
                "No handwriting text was recognized; review the image and enter text manually."
            )
        return {
            "text": text,
            "lines": recognized,
            "confidence": None,
            "confidence_note": "TrOCR does not provide calibrated text confidence.",
            "device": self.device,
            "review_required": True,
            "warnings": warnings,
        }


def recognize_handwriting(image_path: str | Path) -> dict:
    path = Path(image_path)
    if not path.is_file():
        raise FileNotFoundError(f"Image file not found: {path}")
    try:
        with Image.open(path) as image:
            return TrOCRHandwritingRecognizer().recognize_image(image)
    except HandwritingRecognitionUnavailableError:
        raise
    except Exception as exc:
        raise ValueError(f"Unable to read handwriting image '{path.name}': {exc}") from exc


def recognize_handwriting_pdf(
    pdf_path: str | Path,
    dpi: int = 240,
    recognizer: TrOCRHandwritingRecognizer | None = None,
) -> list[dict]:
    if dpi <= 0:
        raise ValueError("DPI must be positive")
    path = validate_pdf_file(pdf_path)
    active_recognizer = recognizer or TrOCRHandwritingRecognizer()
    results = []
    with fitz.open(path) as document:
        matrix = fitz.Matrix(dpi / 72, dpi / 72)
        for page_number, page in enumerate(document, start=1):
            pixmap = page.get_pixmap(matrix=matrix, alpha=False)
            image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
            result = active_recognizer.recognize_image(image)
            results.append({"page": page_number, **result})
    return results
