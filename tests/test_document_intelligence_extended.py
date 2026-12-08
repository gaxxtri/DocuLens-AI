from pypdf import PdfReader

from modules.conversion.to_excel import tables_to_excel
from modules.document_intelligence.form_filling import fill_form, list_form_fields
from modules.document_intelligence.invoice_extraction import extract_invoice
from modules.document_intelligence.receipt_extraction import extract_receipt


def test_invoice_fields_and_line_items(invoice_pdf):
    invoice = extract_invoice(invoice_pdf)
    assert invoice["invoice_number"] == "INV-2048"
    assert invoice["invoice_date"] == "2026-10-12"
    assert invoice["due_date"] == "2026-11-12"
    assert invoice["seller_name"] == "Example Office Supplies"
    assert invoice["buyer_name"] == "Northwind Research"
    assert invoice["subtotal"] == "125.00"
    assert invoice["tax"] == "25.00"
    assert invoice["total_amount"] == "150.00"
    assert invoice["currency"] == "USD"
    assert len(invoice["line_items"]) == 2
    assert invoice["review_required"] is True
    assert any("heuristic" in warning for warning in invoice["warnings"])


def test_receipt_fields_and_line_items(receipt_pdf):
    receipt = extract_receipt(receipt_pdf)
    assert receipt["merchant_name"] == "Corner Market"
    assert receipt["transaction_date"] == "2026-10-15"
    assert receipt["tax"] == "0.46"
    assert receipt["total_amount"] == "6.21"
    assert receipt["subtotal"] == "5.75"
    assert receipt["items"]["description"].tolist() == ["Apples", "Bread"]
    assert receipt["review_required"] is True
    assert any("heuristic" in warning for warning in receipt["warnings"])


def test_invoice_alternate_labels_dates_currency_and_line_items(invoice_variation_pdf):
    invoice = extract_invoice(invoice_variation_pdf)
    assert invoice["invoice_number"] == "AC-458/26"
    assert invoice["invoice_date"] == "12 Oct 2025"
    assert invoice["due_date"] == "12 Nov 2025"
    assert invoice["seller_name"] == "Northshore Analytics Ltd."
    assert invoice["buyer_name"] == "Northwind Robotics"
    assert invoice["subtotal"] == "400.00"
    assert invoice["tax"] == "80.00"
    assert invoice["total_amount"] == "480.00"
    assert invoice["currency"] == "EUR"
    assert invoice["line_items"].to_dict("records") == [{
        "description": "Design review",
        "quantity": "2",
        "unit_price": "200.00",
        "amount": "400.00",
    }]


def test_invoice_unusual_labels_amount_payable_and_multiple_items(invoice_unusual_pdf):
    invoice = extract_invoice(invoice_unusual_pdf)
    assert invoice["invoice_number"] == "OP-9901"
    assert invoice["invoice_date"] == "1/9/2026"
    assert invoice["seller_name"] == "Oak & Pine Services"
    assert invoice["subtotal"] == "$1,200.00"
    assert invoice["tax"] == "$99.00"
    assert invoice["total_amount"] == "$1,299.00"
    assert invoice["currency"] == "USD"
    assert invoice["line_items"].to_dict("records") == [
        {
            "description": "Planning",
            "quantity": "2",
            "unit_price": "$500.00",
            "amount": "$1,000.00",
        },
        {
            "description": "Review",
            "quantity": "1",
            "unit_price": "$200.00",
            "amount": "$200.00",
        },
    ]


def test_receipt_alternate_date_currency_quantity_and_total(receipt_variation_pdf):
    receipt = extract_receipt(receipt_variation_pdf)
    assert receipt["merchant_name"] == "Northside Deli"
    assert receipt["transaction_date"] == "18 Oct 2025"
    assert receipt["subtotal"] == "16.20"
    assert receipt["tax"] == "3.24"
    assert receipt["total_amount"] == "19.44"
    assert receipt["currency"] == "EUR"
    assert receipt["items"].to_dict("records") == [
        {"description": "Sandwich", "quantity": "2", "price": "6.50"},
        {"description": "Coffee", "quantity": "1", "price": "3.20"},
    ]


def test_receipt_scanned_pdf_uses_ocr_without_mixing_tax_and_total(receipt_scanned_pdf):
    from modules.ocr.printed_text import tesseract_available
    import pytest

    if not tesseract_available():
        pytest.skip("Tesseract is required for scanned receipt OCR")
    receipt = extract_receipt(receipt_scanned_pdf)
    assert receipt["merchant_name"] == "Harbor Coffee"
    assert receipt["transaction_date"] == "2026-10-21"
    assert receipt["subtotal"] == "$7.00"
    assert receipt["tax"] == "$0.70"
    assert receipt["total_amount"] == "$7.70"
    assert receipt["currency"] == "USD"
    assert receipt["items"].to_dict("records") == [
        {"description": "Coffee", "quantity": "2", "price": "$3.50"}
    ]
    assert any("OCR" in warning for warning in receipt["warnings"])


def test_missing_invoice_fields_are_reported_for_manual_review(tmp_path):
    from reportlab.pdfgen import canvas

    source = tmp_path / "incomplete_invoice.pdf"
    pdf = canvas.Canvas(str(source))
    pdf.drawString(72, 720, "Simple Invoice")
    pdf.drawString(72, 690, "Vendor: Northwind Repair")
    pdf.save()

    invoice = extract_invoice(source)
    assert invoice["review_required"] is True
    assert invoice["invoice_number"] == ""
    assert invoice["total_amount"] == ""
    assert any("Invoice number was not detected" in warning
               for warning in invoice["warnings"])
    assert any("Total was not detected" in warning
               for warning in invoice["warnings"])


def test_missing_receipt_fields_are_reported_for_manual_review(tmp_path):
    from reportlab.pdfgen import canvas

    source = tmp_path / "incomplete_receipt.pdf"
    pdf = canvas.Canvas(str(source))
    pdf.drawString(72, 720, "Corner Shop")
    pdf.drawString(72, 690, "Soap 2.50")
    pdf.save()

    receipt = extract_receipt(source)
    assert receipt["review_required"] is True
    assert receipt["subtotal"] == ""
    assert receipt["tax"] == ""
    assert receipt["total_amount"] == ""
    assert any("Subtotal was not detected" in warning
               for warning in receipt["warnings"])
    assert any("Tax was not detected" in warning
               for warning in receipt["warnings"])
    assert any("Total was not detected" in warning
               for warning in receipt["warnings"])


def test_scanned_invoice_fields_are_ocr_extracted(invoice_scanned_pdf):
    from modules.ocr.printed_text import tesseract_available
    import pytest

    if not tesseract_available():
        pytest.skip("Tesseract is required for scanned invoice OCR")
    invoice = extract_invoice(invoice_scanned_pdf)
    assert invoice["invoice_number"] == "SCAN-2049"
    assert invoice["seller_name"] == "Northwind Repair"
    assert invoice["invoice_date"] == "2026-10-20"
    assert invoice["subtotal"] == "$100.00"
    assert invoice["tax"] == "$10.00"
    assert invoice["total_amount"] == "$110.00"
    assert invoice["currency"] == "USD"
    assert any("OCR" in warning for warning in invoice["warnings"])


def test_scanned_invoice_without_tesseract_is_flagged_for_manual_review(
    invoice_scanned_pdf, monkeypatch
):
    from modules.ocr import printed_text

    def unavailable(*args, **kwargs):
        raise RuntimeError("Tesseract OCR is unavailable")

    monkeypatch.setattr(printed_text, "ocr_pdf", unavailable)
    invoice = extract_invoice(invoice_scanned_pdf)
    assert invoice["invoice_number"] == ""
    assert invoice["total_amount"] == ""
    assert any("OCR could not read" in warning for warning in invoice["warnings"])
    assert invoice["review_required"] is True


def test_fillable_pdf_form(form_pdf, tmp_path):
    fields = list_form_fields(form_pdf)
    assert set(fields) == {"customer_name", "reference"}
    filled = fill_form(
        form_pdf,
        {"customer_name": "Ada Lovelace", "reference": "QA-100"},
        tmp_path / "filled.pdf",
    )
    result_fields = PdfReader(str(filled)).get_fields()
    assert result_fields["customer_name"]["/V"] == "Ada Lovelace"
    assert result_fields["reference"]["/V"] == "QA-100"


def test_document_tables_export(feature_pdf, tmp_path):
    output = tables_to_excel(feature_pdf, tmp_path / "tables.xlsx")
    assert output.exists() and output.stat().st_size > 0
