import os
from pathlib import Path
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).parents[1] / "app.py"
NAVIGATION_PAGES = [
    "Dashboard", "PDF Extraction", "PDF Manipulation", "PDF Conversion",
    "OCR Processing", "Document Intelligence", "PDF Generation",
    "RAG Chat Assistant", "Settings", "About",
]


def test_app_startup_and_all_navigation_pages():
    app = AppTest.from_file(str(APP_PATH)).run()
    assert not app.exception
    assert "PDF Intelligence Platform" in [title.value for title in app.title]
    for page in NAVIGATION_PAGES:
        navigation = next(radio for radio in app.radio if radio.label == "Navigation")
        navigation.set_value(page).run()
        assert not app.exception, f"Streamlit page failed: {page}"


def test_dashboard_quick_extraction_downloads_text(feature_pdf):
    app = AppTest.from_file(str(APP_PATH)).run()
    app.file_uploader[0].set_value(
        ("feature_fixture.pdf", feature_pdf.read_bytes(), "application/pdf")
    ).run()
    next(button for button in app.button if button.label == "Extract text").click().run()
    assert not app.exception
    assert any("Normal paragraph" in item.value for item in app.text_area)
    assert any(item.label == "Download TXT" for item in app.get("download_button"))
    assert any("feature_fixture.pdf" in item.value for item in app.markdown)


def test_dashboard_feature_card_opens_its_module():
    app = AppTest.from_file(str(APP_PATH)).run()
    next(
        button for button in app.button
        if button.key == "dashboard_open_PDF Extraction"
    ).click().run()
    assert not app.exception
    assert app.radio[0].value == "PDF Extraction"


def test_rag_chat_renders_answer_and_source_citation(monkeypatch):
    from ui.rag_ui import OllamaLLM

    monkeypatch.setattr(
        OllamaLLM, "check_installation", lambda self: (True, "Ollama is reachable")
    )
    monkeypatch.setattr(OllamaLLM, "list_models", lambda self: ["llama3.2"])
    app = AppTest.from_file(str(APP_PATH)).run()
    app.session_state["rag_store"] = SimpleNamespace(texts=["Total: $42"])
    app.session_state["rag_documents"] = ["fixture.pdf"]
    app.session_state["rag_history"] = [{
        "question": "What is the total?",
        "answer": "The total is $42.",
        "sources": [{
            "metadata": {"document": "fixture.pdf", "page": 1},
            "score": 0.92,
            "text": "Total: $42",
        }],
    }]
    app.radio[0].set_value("RAG Chat Assistant").run()
    assert not app.exception
    assert any("The total is $42." in item.value for item in app.markdown)
    assert any("fixture.pdf — page 1" in item.value for item in app.markdown)
    assert any("Total: $42" in item.value for item in app.text)


def test_extraction_upload_reports_invalid_pdf():
    app = AppTest.from_file(str(APP_PATH)).run()
    app.radio[0].set_value("PDF Extraction").run()
    app.file_uploader[0].set_value(("invalid.pdf", b"not a PDF", "application/pdf")).run()
    assert not app.exception
    assert any("signature" in item.value.lower() for item in app.error)


def test_extraction_upload_processes_pdf_and_shows_download(feature_pdf):
    app = AppTest.from_file(str(APP_PATH)).run()
    app.radio[0].set_value("PDF Extraction").run()
    app.file_uploader[0].set_value(
        ("feature_fixture.pdf", feature_pdf.read_bytes(), "application/pdf")
    ).run()
    assert not app.exception
    assert any("Normal paragraph" in item.value for item in app.text)
    assert any(item.label == "Download TXT" for item in app.get("download_button"))


def test_multiple_pdf_extraction_ui(feature_pdf, invoice_pdf):
    app = AppTest.from_file(str(APP_PATH)).run()
    app.radio[0].set_value("PDF Extraction").run()
    app.selectbox[0].set_value("Multiple PDFs (text)").run()
    app.file_uploader[0].set_value([
        ("feature_fixture.pdf", feature_pdf.read_bytes(), "application/pdf"),
        ("invoice_fixture.pdf", invoice_pdf.read_bytes(), "application/pdf"),
    ]).run()
    assert not app.exception
    assert any("PDF Intelligence QA Fixture" in item.value for item in app.text_area)
    assert any(item.label == "Download TXT" for item in app.get("download_button"))


def test_conversion_button_processes_and_exposes_output(feature_pdf):
    app = AppTest.from_file(str(APP_PATH)).run()
    app.radio[0].set_value("PDF Conversion").run()
    app.file_uploader[0].set_value(
        ("feature_fixture.pdf", feature_pdf.read_bytes(), "application/pdf")
    ).run()
    app.button[0].click().run()
    assert not app.exception
    assert any(item.label == "Download TXT" for item in app.get("download_button"))


def test_docx_conversion_ui_returns_download(complex_conversion_pdf):
    app = AppTest.from_file(str(APP_PATH)).run()
    app.radio[0].set_value("PDF Conversion").run()
    next(box for box in app.selectbox if box.label == "Convert to").set_value("DOCX")
    app.file_uploader[0].set_value(
        ("complex_conversion_fixture.pdf", complex_conversion_pdf.read_bytes(),
         "application/pdf")
    ).run()
    next(button for button in app.button if button.label == "Convert").click().run()
    assert not app.exception
    assert any(item.label == "Download DOCX" for item in app.get("download_button"))


def test_report_generation_button_returns_download():
    app = AppTest.from_file(str(APP_PATH)).run()
    navigation = next(radio for radio in app.radio if radio.label == "Navigation")
    navigation.set_value("PDF Generation").run()
    app.button[0].click().run()
    assert not app.exception
    assert any(item.label == "Download report" for item in app.get("download_button"))


def test_ocr_ui_runs_ocr_or_reports_missing_tesseract(scanned_pdf):
    from modules.ocr.printed_text import tesseract_available

    app = AppTest.from_file(str(APP_PATH)).run()
    navigation = next(radio for radio in app.radio if radio.label == "Navigation")
    navigation.set_value("OCR Processing").run()
    app.file_uploader[0].set_value(
        ("scanned_fixture.pdf", scanned_pdf.read_bytes(), "application/pdf")
    ).run()
    app.button[0].click().run()
    assert not app.exception
    if tesseract_available():
        assert any("SCANNED QA TEXT 8391" in item.value for item in app.text)
        assert any("confidence" in item.value.lower() for item in app.caption)
        assert any(item.label == "Download OCR text" for item in app.get("download_button"))
    else:
        assert any("Tesseract" in item.value for item in app.error)


def test_merge_ui_generates_download(feature_pdf, invoice_pdf):
    app = AppTest.from_file(str(APP_PATH)).run()
    navigation = next(radio for radio in app.radio if radio.label == "Navigation")
    navigation.set_value("PDF Manipulation").run()
    app.file_uploader[0].set_value([
        ("feature_fixture.pdf", feature_pdf.read_bytes(), "application/pdf"),
        ("invoice_fixture.pdf", invoice_pdf.read_bytes(), "application/pdf"),
    ]).run()
    next(button for button in app.button if button.label == "Merge PDFs").click().run()
    assert not app.exception
    assert any(item.label == "Download merged PDF" for item in app.get("download_button"))


def test_invoice_review_ui_offers_corrected_json_download(invoice_pdf):
    app = AppTest.from_file(str(APP_PATH)).run()
    navigation = next(radio for radio in app.radio if radio.label == "Navigation")
    navigation.set_value("Document Intelligence").run()
    app.file_uploader[0].set_value(
        ("invoice_fixture.pdf", invoice_pdf.read_bytes(), "application/pdf")
    ).run()
    assert not app.exception
    assert any(item.label == "Download corrected invoice JSON"
               for item in app.get("download_button"))
    assert any("Automated invoice extraction is heuristic" in item.value
               for item in app.warning)
    assert any(item.label == "Invoice Number" for item in app.text_input)


def test_receipt_review_ui_exposes_subtotal_warning_and_corrected_json_download(
    receipt_variation_pdf,
):
    app = AppTest.from_file(str(APP_PATH)).run()
    navigation = next(radio for radio in app.radio if radio.label == "Navigation")
    navigation.set_value("Document Intelligence").run()
    next(box for box in app.selectbox if box.label == "Feature").set_value(
        "Receipt extraction"
    )
    app.file_uploader[0].set_value(
        ("receipt_variation_fixture.pdf", receipt_variation_pdf.read_bytes(),
         "application/pdf")
    ).run()
    assert not app.exception
    assert any("Automated receipt extraction is heuristic" in item.value
               for item in app.warning)
    assert any(item.label == "Subtotal" for item in app.text_input)
    assert any(item.label == "Tax" for item in app.text_input)
    assert any(item.label == "Download corrected receipt JSON"
               for item in app.get("download_button"))


@pytest.mark.skipif(
    os.getenv("PDF_APP_RUN_LIVE_HANDWRITING") != "1",
    reason="Set PDF_APP_RUN_LIVE_HANDWRITING=1 to run the real TrOCR UI workflow",
)
def test_handwriting_ui_runs_local_model_and_offers_download():
    fixture = Path(__file__).parent / "fixtures" / "handwriting_fixture.png"
    app = AppTest.from_file(str(APP_PATH)).run()
    navigation = next(radio for radio in app.radio if radio.label == "Navigation")
    navigation.set_value("OCR Processing").run()
    next(radio for radio in app.radio if radio.label == "OCR mode").set_value(
        "Handwritten text"
    )
    app.file_uploader[0].set_value(
        ("handwriting_fixture.png", fixture.read_bytes(), "image/png")
    ).run()
    next(button for button in app.button if button.label == "Recognize handwriting").click().run()
    assert not app.exception
    assert not app.error
    assert any("invoice" in item.value.lower() for item in app.text_area)
    assert any(item.label == "Download recognized text"
               for item in app.get("download_button"))
