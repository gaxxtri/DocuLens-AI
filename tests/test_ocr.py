import os
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFont

from modules.ocr.handwritten_text import (
    HandwritingRecognitionUnavailableError,
    TrOCRHandwritingRecognizer,
    recognize_handwriting,
    segment_handwriting_lines,
)


def test_handwriting_line_segmentation_returns_text_line():
    image = Image.new("RGB", (1200, 180), "white")
    draw = ImageDraw.Draw(image)
    draw.text((30, 40), "Handwritten sample", fill="black", font=ImageFont.load_default(size=48))
    lines = segment_handwriting_lines(np.array(image))
    assert len(lines) == 1
    assert lines[0].shape[0] > 20
    assert lines[0].shape[1] > 100


def test_handwriting_line_segmentation_handles_multiple_lines_and_blank_images():
    image = Image.new("RGB", (1200, 260), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=48)
    draw.text((30, 30), "First handwritten line", fill="black", font=font)
    draw.text((30, 130), "Second handwritten line", fill="black", font=font)
    lines = segment_handwriting_lines(np.array(image))
    assert len(lines) == 2
    assert segment_handwriting_lines(np.full((200, 400), 255, dtype=np.uint8)) == []


def test_missing_handwriting_image_has_clear_error():
    with pytest.raises(FileNotFoundError, match="missing.png"):
        recognize_handwriting(Path("missing.png"))


def test_uncached_handwriting_model_has_actionable_error(tmp_path):
    recognizer = TrOCRHandwritingRecognizer(
        model_name="model-that-does-not-exist",
        cache_dir=tmp_path,
        local_files_only=True,
    )
    with pytest.raises(
        HandwritingRecognitionUnavailableError,
        match="model-that-does-not-exist",
    ):
        recognizer._load()


def test_blank_handwriting_image_requires_manual_review():
    result = TrOCRHandwritingRecognizer().recognize_image(
        Image.new("RGB", (400, 200), "white")
    )
    assert result["text"] == ""
    assert result["review_required"] is True
    assert any("No handwriting lines" in warning for warning in result["warnings"])


@pytest.mark.skipif(
    os.getenv("PDF_APP_RUN_LIVE_HANDWRITING") != "1",
    reason="Set PDF_APP_RUN_LIVE_HANDWRITING=1 to run local TrOCR inference",
)
def test_live_trocr_recognizes_generated_handwriting():
    fixture = Path(__file__).parent / "fixtures" / "handwriting_fixture.png"
    result = TrOCRHandwritingRecognizer(
        device="cpu", local_files_only=True
    ).recognize_image(
        Image.open(fixture)
    )
    assert "invoice" in result["text"].lower()
    assert result["lines"]
    assert result["device"] == "cpu"
    assert result["confidence"] is None
    assert result["review_required"] is True
