from pathlib import Path

from pypdf import PdfReader
from pypdf.constants import UserAccessPermissions

from modules.manipulation.compression import compress_pdf
from modules.manipulation.combine import combine_selected_pages
from modules.manipulation.page_selection import remove_pages, reorder_pages
from modules.manipulation.security import protect_pdf
from modules.manipulation.split import extract_selected_pages
from modules.manipulation.watermark import add_text_watermark


def test_selected_pages_reorder_watermark_and_compression(feature_pdf, tmp_path):
    selected = extract_selected_pages(feature_pdf, "2,4", tmp_path / "selected.pdf")
    reader = PdfReader(str(selected))
    assert len(reader.pages) == 2
    assert "Second page content" in reader.pages[0].extract_text()
    assert "Embedded image page" in reader.pages[1].extract_text()

    reordered = reorder_pages(feature_pdf, "3,1", tmp_path / "reordered.pdf")
    reordered_reader = PdfReader(str(reordered))
    assert "Landscape page content" in reordered_reader.pages[0].extract_text()

    watermarked = add_text_watermark(
        feature_pdf, "QA WATERMARK", 0.4, 45, tmp_path / "watermarked.pdf", "1,3"
    )
    import pymupdf as fitz
    with fitz.open(watermarked) as watermark_document:
        assert watermark_document[0].get_images()
        assert watermark_document[2].get_images()
        assert not watermark_document[1].get_images()

    original_size = feature_pdf.stat().st_size
    compression = compress_pdf(feature_pdf, tmp_path / "compressed.pdf")
    compressed_reader = PdfReader(compression["output"])
    assert len(compressed_reader.pages) == 4
    assert feature_pdf.stat().st_size == original_size
    assert compression["compressed_size"] > 0


def test_combine_pages_from_multiple_documents(feature_pdf, invoice_pdf, tmp_path):
    combined = combine_selected_pages(
        [(feature_pdf, "2"), (invoice_pdf, "1")],
        tmp_path / "combined.pdf",
    )
    pages = PdfReader(str(combined)).pages
    assert len(pages) == 2
    assert "Second page content" in pages[0].extract_text()
    assert "INV-2048" in pages[1].extract_text()


def test_image_watermark_is_applied_only_to_selected_pages(feature_pdf, tmp_path):
    from modules.manipulation.watermark import add_image_watermark

    image_path = Path(__file__).parent / "fixtures" / "embedded_fixture.png"
    result = add_image_watermark(
        feature_pdf, image_path, 0.5, 37, tmp_path / "image_watermarked.pdf", "2"
    )
    import pymupdf as fitz
    with fitz.open(result) as document:
        assert document[1].get_images()
        assert not document[0].get_images()


def test_pdf_encryption_and_permissions(feature_pdf, tmp_path):
    output = protect_pdf(
        feature_pdf, "correct horse", tmp_path / "protected.pdf",
        allow_print=False, allow_copy=False, allow_modify=False,
    )
    reader = PdfReader(str(output))
    assert reader.is_encrypted
    assert reader.decrypt("wrong password") == 0
    assert reader.decrypt("correct horse") > 0
    assert len(reader.pages) == 4
    assert not reader.user_access_permissions & UserAccessPermissions.PRINT
    assert not reader.user_access_permissions & UserAccessPermissions.EXTRACT
    assert not reader.user_access_permissions & UserAccessPermissions.MODIFY


def test_invalid_page_selection_is_rejected(feature_pdf, tmp_path):
    try:
        extract_selected_pages(feature_pdf, "0,99", tmp_path / "bad.pdf")
    except ValueError as exc:
        assert "outside" in str(exc)
    else:
        raise AssertionError("Invalid page selection must fail")

    try:
        remove_pages(feature_pdf, "3-1", tmp_path / "bad.pdf")
    except ValueError:
        pass
    else:
        raise AssertionError("Descending page ranges must fail")
