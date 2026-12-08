import cv2
import numpy as np
import pytest

from modules.ocr.preprocessing import preprocess_image
from modules.ocr.printed_text import ocr_image, ocr_pdf, tesseract_available
from modules.ocr.scanned_pdf import detect_scanned_pages


def test_image_preprocessing_and_scanned_page_detection(scanned_pdf):
    source = np.full((100, 200, 3), 255, dtype=np.uint8)
    cv2.putText(source, "QA", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    processed = preprocess_image(source)
    assert processed.ndim == 2
    assert set(np.unique(processed)) <= {0, 255}
    assert detect_scanned_pages(scanned_pdf) == [1]


@pytest.mark.skipif(not tesseract_available(), reason="Tesseract executable is not installed")
def test_printed_ocr_recognizes_scanned_fixture(scanned_pdf):
    result = ocr_pdf(scanned_pdf, dpi=250)
    assert result[0]["page"] == 1
    assert "SCANNED QA TEXT 8391" in result[0]["text"]
    assert result[0]["recognized_words"] >= 5
    assert result[0]["confidence"] is not None
    assert 0 <= result[0]["confidence"] <= 100


@pytest.mark.skipif(not tesseract_available(), reason="Tesseract executable is not installed")
def test_printed_ocr_recognizes_generated_scan_image(scanned_pdf):
    image_path = scanned_pdf.with_suffix(".png")
    result = ocr_image(image_path, include_confidence=True)
    assert "SCANNED QA TEXT 8391" in result["text"]
    assert result["recognized_words"] >= 5
    assert result["confidence"] is not None


def test_missing_tesseract_has_actionable_error(scanned_pdf, monkeypatch):
    import pytesseract

    monkeypatch.setattr(pytesseract.pytesseract, "tesseract_cmd", "tesseract-not-installed")
    with pytest.raises(RuntimeError, match="Tesseract"):
        ocr_pdf(scanned_pdf)
