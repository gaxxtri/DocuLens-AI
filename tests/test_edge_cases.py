from pathlib import Path

import pytest
from pypdf import PdfWriter, PdfReader

from modules.conversion.to_csv import tables_to_csv
from modules.conversion.to_excel import tables_to_excel
from modules.extraction.text import extract_text_pages
from modules.manipulation.compression import compress_pdf
from modules.manipulation.crop import crop_pdf
from modules.rag.vector_store import FaissVectorStore
from utils.exceptions import InvalidPDFError
from utils.validators import validate_pdf_file


class SmallEmbeddings:
    def embed_documents(self, texts):
        return [[1.0, 0.0] for _ in texts]

    def embed_query(self, query):
        return [1.0, 0.0]


def test_missing_corrupted_empty_and_encrypted_pdfs(feature_pdf, tmp_path):
    with pytest.raises(InvalidPDFError, match="not found"):
        extract_text_pages(tmp_path / "missing.pdf")

    corrupted = tmp_path / "corrupted.pdf"
    corrupted.write_bytes(b"%PDF-corrupted body")
    with pytest.raises(Exception):
        extract_text_pages(corrupted)

    empty = tmp_path / "empty.pdf"
    PdfWriter().write(str(empty))
    assert extract_text_pages(empty) == []

    encrypted = tmp_path / "encrypted.pdf"
    writer = PdfWriter()
    writer.append(str(feature_pdf))
    writer.encrypt("secret")
    with encrypted.open("wb") as handle:
        writer.write(handle)
    with pytest.raises(InvalidPDFError, match="password"):
        extract_text_pages(encrypted)
    encrypted_reader = PdfReader(str(encrypted))
    assert encrypted_reader.is_encrypted
    assert encrypted_reader.decrypt("secret") > 0


def test_no_tables_and_invalid_conversion_selection(tmp_path):
    pdf_path = tmp_path / "text_only.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    with pdf_path.open("wb") as handle:
        writer.write(handle)
    with pytest.raises(ValueError, match="No tables"):
        tables_to_excel(pdf_path, tmp_path / "empty.xlsx")
    with pytest.raises(ValueError, match="No tables"):
        tables_to_csv(pdf_path, tmp_path / "empty.csv")


def test_unsupported_file_extension_is_rejected(tmp_path):
    unsupported = tmp_path / "document.txt"
    unsupported.write_text("not a PDF", encoding="utf-8")
    with pytest.raises(InvalidPDFError, match="Only PDF"):
        validate_pdf_file(unsupported)


def test_large_multipage_pdf_remains_extractable(tmp_path):
    pdf_path = tmp_path / "many_pages.pdf"
    writer = PdfWriter()
    for _ in range(60):
        writer.add_blank_page(width=612, height=792)
    with pdf_path.open("wb") as handle:
        writer.write(handle)
    assert len(extract_text_pages(pdf_path)) == 60
    compressed = compress_pdf(pdf_path, tmp_path / "many_pages_compressed.pdf")
    assert PdfReader(compressed["output"]).get_num_pages() == 60


def test_vector_store_rejects_misaligned_inputs():
    store = FaissVectorStore(SmallEmbeddings())
    with pytest.raises(ValueError, match="metadata"):
        store.add(["one", "two"], [{"document": "only-one"}])
    with pytest.raises(ValueError, match="At least one"):
        store.add([], [])


def test_source_pdfs_are_not_overwritten(feature_pdf, tmp_path):
    source_bytes = feature_pdf.read_bytes()
    with pytest.raises(ValueError, match="must not overwrite"):
        compress_pdf(feature_pdf, feature_pdf)
    with pytest.raises(ValueError, match="must not overwrite"):
        crop_pdf(feature_pdf, "1", 10, 10, 500, 700, feature_pdf)
    assert feature_pdf.read_bytes() == source_bytes


def test_invalid_crop_bounds_are_rejected(feature_pdf, tmp_path):
    with pytest.raises(ValueError, match="Crop rectangle"):
        crop_pdf(feature_pdf, "1", 10, 10, 700, 900, tmp_path / "bad_crop.pdf")
