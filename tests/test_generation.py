from modules.generation.reports import generate_report
from modules.generation.invoices import generate_invoice


def test_generate_report_and_invoice(tmp_path):
    report = tmp_path / "report.pdf"
    generate_report(report, "Test Report", [{"heading": "Summary", "body": "Complete"}])
    assert report.exists() and report.stat().st_size > 0

    invoice = tmp_path / "invoice.pdf"
    generate_invoice(invoice, {
        "invoice_number": "1", "invoice_date": "2026-01-01",
        "seller": "Seller", "buyer": "Buyer", "total": "$10",
        "line_items": [["Item", "1", "$10", "$10"]],
    })
    assert invoice.exists() and invoice.stat().st_size > 0
