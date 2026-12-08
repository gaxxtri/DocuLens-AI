import streamlit as st
import pymupdf as fitz
from utils.file_handler import temporary_directory
from modules.conversion.to_txt import pdf_to_text
from modules.conversion.to_docx import pdf_to_docx
from modules.conversion.to_excel import tables_to_excel
from modules.conversion.to_csv import tables_to_csv
from modules.conversion.to_html import pdf_to_html
from modules.conversion.to_images import pdf_to_images
from ui.components import record_uploads, render_page_header


def render_conversion() -> None:
    render_page_header(
        "PDF Conversion",
        "Convert PDF content into editable and data-friendly formats.",
        "swap_horiz",
    )
    conversion = st.selectbox("Convert to", ["TXT", "DOCX", "Excel", "CSV", "HTML", "Images"])
    uploaded = st.file_uploader("Upload PDF", type=["pdf"], key="conversion_pdf")
    record_uploads(uploaded)
    if not uploaded:
        st.info("Upload a PDF to begin.")
        return
    try:
        with temporary_directory() as directory:
            path = directory / uploaded.name
            path.write_bytes(uploaded.getvalue())
            with fitz.open(path) as document:
                page_count = document.page_count
            page_selection = st.text_input(
                f"Pages (1–{page_count}; comma-separated ranges; blank for all)",
                "All pages",
            )
            selection = (
                None if page_selection.strip().lower() in ("", "all", "all pages")
                else page_selection
            )
            if st.button("Convert"):
                if conversion == "TXT":
                    output = directory / "converted.txt"
                    pdf_to_text(path, output, selection)
                    st.download_button("Download TXT", output.read_bytes(), "converted.txt")
                elif conversion == "DOCX":
                    output = directory / "converted.docx"
                    pdf_to_docx(path, output, page_selection=selection)
                    st.download_button("Download DOCX", output.read_bytes(), "converted.docx")
                elif conversion == "Excel":
                    output = directory / "tables.xlsx"
                    tables_to_excel(path, output, selection)
                    st.download_button("Download Excel", output.read_bytes(), "tables.xlsx")
                elif conversion == "CSV":
                    outputs = tables_to_csv(path, directory / "table.csv", selection)
                    for index, output in enumerate(outputs, start=1):
                        st.download_button(f"Download CSV {index}", output.read_bytes(),
                                           output.name)
                elif conversion == "HTML":
                    output = directory / "converted.html"
                    pdf_to_html(path, output, page_selection=selection)
                    st.download_button("Download HTML", output.read_bytes(), "converted.html")
                else:
                    image_format = st.selectbox("Format", ["png", "jpeg"])
                    outputs = pdf_to_images(path, directory / "images", image_format,
                                            selection=selection)
                    for output in outputs:
                        st.download_button(output.name, output.read_bytes(), output.name)
    except Exception as exc:
        st.error(str(exc))
