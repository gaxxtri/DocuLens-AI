import streamlit as st
import json
from modules.document_intelligence.receipt_extraction import extract_receipt
from modules.document_intelligence.invoice_extraction import extract_invoice
from modules.document_intelligence.form_filling import list_form_fields, fill_form
from modules.document_intelligence.table_to_excel import export_document_tables
from utils.file_handler import temporary_directory
from ui.components import record_uploads, render_page_header


def render_document_intelligence() -> None:
    render_page_header(
        "Document Intelligence",
        "Extract structured invoice, receipt, table and form data for review.",
        "psychology",
    )
    feature = st.selectbox("Feature", ["Invoice extraction", "Receipt extraction",
                                       "Tables to Excel", "PDF form fields"])
    uploaded = st.file_uploader("Upload PDF", type=["pdf"], key="document_pdf")
    record_uploads(uploaded)
    if not uploaded:
        return
    try:
        with temporary_directory() as directory:
            path = directory / uploaded.name
            path.write_bytes(uploaded.getvalue())
            if feature == "Invoice extraction":
                data = extract_invoice(path)
                st.warning("\n".join(data["warnings"]))
                st.subheader("Review and correct extracted fields")
                corrected = {}
                for key in (
                    "invoice_number", "invoice_date", "due_date", "seller_name",
                    "buyer_name", "subtotal", "tax", "total_amount", "currency",
                ):
                    corrected[key] = st.text_input(
                        key.replace("_", " ").title(), str(data[key]),
                        key=f"invoice_correction_{key}",
                    )
                corrected["line_items"] = st.data_editor(
                    data["line_items"], num_rows="dynamic",
                    use_container_width=True, key="invoice_line_items",
                ).to_dict(orient="records")
                corrected["review_required"] = True
                corrected["extraction_warnings"] = data["warnings"]
                st.download_button(
                    "Download corrected invoice JSON",
                    json.dumps(corrected, indent=2).encode(),
                    "corrected_invoice.json",
                )
                st.text_area("Raw text", data["raw_text"], height=200)
            elif feature == "Receipt extraction":
                data = extract_receipt(path)
                st.warning("\n".join(data["warnings"]))
                st.subheader("Review and correct extracted fields")
                corrected = {}
                for key in (
                    "merchant_name", "transaction_date", "subtotal", "tax",
                    "total_amount", "currency",
                ):
                    corrected[key] = st.text_input(
                        key.replace("_", " ").title(), str(data[key]),
                        key=f"receipt_correction_{key}",
                    )
                corrected["items"] = st.data_editor(
                    data["items"], num_rows="dynamic",
                    use_container_width=True, key="receipt_items",
                ).to_dict(orient="records")
                corrected["review_required"] = True
                corrected["extraction_warnings"] = data["warnings"]
                st.download_button(
                    "Download corrected receipt JSON",
                    json.dumps(corrected, indent=2).encode(),
                    "corrected_receipt.json",
                )
                st.text_area("Raw text", data["raw_text"], height=200)
            elif feature == "Tables to Excel":
                if st.button("Export tables"):
                    output = directory / "document_tables.xlsx"
                    export_document_tables(path, output)
                    st.download_button("Download Excel", output.read_bytes(), "document_tables.xlsx")
            else:
                fields = list_form_fields(path)
                st.json(fields)
                if fields:
                    values = {}
                    for name in fields:
                        values[name] = st.text_input(name)
                    if st.button("Fill form"):
                        output = directory / "filled.pdf"
                        fill_form(path, values, output)
                        st.download_button("Download filled PDF", output.read_bytes(), "filled.pdf")
    except Exception as exc:
        st.error(str(exc))
