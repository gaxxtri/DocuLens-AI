import streamlit as st
from modules.generation.reports import generate_report
from modules.generation.invoices import generate_invoice
from modules.generation.forms import generate_form
from utils.file_handler import temporary_directory
from ui.components import render_page_header


def render_generation() -> None:
    render_page_header(
        "PDF Generation",
        "Create polished reports, invoices and fillable forms as PDFs.",
        "note_add",
    )
    kind = st.selectbox("Document type", ["Report", "Invoice", "Blank form"])
    try:
        with temporary_directory() as directory:
            if kind == "Report":
                title = st.text_input("Report title", "Document Report")
                body = st.text_area("Report content", "Enter report content here.")
                if st.button("Generate report"):
                    output = directory / "report.pdf"
                    generate_report(output, title, [{"heading": "Summary", "body": body}])
                    st.download_button("Download report", output.read_bytes(), "report.pdf")
            elif kind == "Invoice":
                invoice_number = st.text_input("Invoice number", "INV-001")
                invoice_date = st.text_input("Invoice date")
                seller = st.text_input("Seller")
                buyer = st.text_input("Buyer")
                total = st.text_input("Total")
                if st.button("Generate invoice"):
                    output = directory / "invoice.pdf"
                    generate_invoice(output, {
                        "invoice_number": invoice_number, "invoice_date": invoice_date,
                        "seller": seller, "buyer": buyer, "total": total,
                        "line_items": [["Service", "1", total, total]],
                    })
                    st.download_button("Download invoice", output.read_bytes(), "invoice.pdf")
            else:
                field_names = st.text_area("One field name per line", "Name\nEmail\nDate")
                if st.button("Generate form"):
                    fields = [{"label": name.strip()} for name in field_names.splitlines() if name.strip()]
                    output = directory / "form.pdf"
                    generate_form(output, fields)
                    st.download_button("Download form", output.read_bytes(), "form.pdf")
    except Exception as exc:
        st.error(str(exc))
