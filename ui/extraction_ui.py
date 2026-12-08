import streamlit as st
import pandas as pd
from io import BytesIO
from pathlib import Path
from modules.extraction.text import extract_text_pages, extract_multiple_text
from modules.extraction.images import extract_images, zip_extracted_images
from modules.extraction.hyperlinks import extract_hyperlinks
from modules.extraction.tables import extract_tables
from modules.extraction.metadata import extract_metadata
from modules.extraction.bookmarks import extract_bookmarks
from modules.extraction.coordinates import extract_text_coordinates
from modules.extraction.graphics import extract_graphics
from modules.extraction.annotations import extract_annotations
from config import OUTPUT_DIR
from utils.file_handler import temporary_directory
from ui.components import record_uploads, render_page_header


def render_extraction() -> None:
    render_page_header(
        "PDF Extraction",
        "Extract text, tables, images, metadata, links and more from your PDFs.",
        "text_snippet",
    )
    feature = st.selectbox("Feature", [
        "Text", "Multiple PDFs (text)", "Images", "Hyperlinks", "Tables",
        "Metadata", "Bookmarks", "Coordinates", "Vector graphics", "Annotations",
    ])
    multiple_files = feature == "Multiple PDFs (text)"
    uploaded = st.file_uploader(
        "Upload PDF documents" if multiple_files else "Upload PDF",
        type=["pdf"], accept_multiple_files=multiple_files,
        key=f"extract_pdf_{feature}",
    )
    if not uploaded:
        st.info("Upload a PDF to begin.")
        return
    record_uploads(uploaded)
    with temporary_directory() as directory:
        try:
            if multiple_files:
                paths = []
                for item in uploaded:
                    pdf_path = directory / Path(item.name).name
                    pdf_path.write_bytes(item.getvalue())
                    paths.append(pdf_path)
                extracted = extract_multiple_text(paths)
                text = "\n\n".join(
                    f"--- {name} ---\n" + "\n\n".join(
                        f"Page {page['page']}:\n{page['text']}" for page in pages
                    )
                    for name, pages in extracted.items()
                )
                st.text_area("Extracted text", text, height=400)
                st.download_button("Download TXT", text.encode(), "extracted_documents.txt")
                return
            pdf_path = directory / Path(uploaded.name).name
            pdf_path.write_bytes(uploaded.getvalue())
            if feature == "Text":
                pages = extract_text_pages(pdf_path)
                for item in pages:
                    with st.expander(f"Page {item['page']}"):
                        st.text(item["text"])
                text = "\n\n".join(f"Page {x['page']}:\n{x['text']}" for x in pages)
                st.download_button("Download TXT", text.encode(), file_name=f"{pdf_path.stem}.txt")
            elif feature == "Images":
                images = extract_images(pdf_path, directory / "images")
                for item in images:
                    st.image(item["path"], caption=f"Page {item['page']}")
                if images:
                    zip_path = directory / "images.zip"
                    zip_extracted_images(images, zip_path)
                    st.download_button("Download images ZIP", zip_path.read_bytes(),
                                       file_name="extracted_images.zip")
            elif feature == "Hyperlinks":
                frame = extract_hyperlinks(pdf_path)
                st.dataframe(frame, use_container_width=True)
                st.download_button("Download CSV", frame.to_csv(index=False).encode(),
                                   file_name="hyperlinks.csv")
            elif feature == "Tables":
                tables = extract_tables(pdf_path)
                if not tables:
                    st.warning("No tables detected.")
                for item in tables:
                    st.subheader(f"Page {item['page']} - Table {item['table']}")
                    st.dataframe(item["dataframe"], use_container_width=True)
                    csv = item["dataframe"].to_csv(index=False)
                    st.download_button("Download this table CSV", csv.encode(),
                                       file_name=f"table_p{item['page']}_{item['table']}.csv")
                    excel = BytesIO()
                    with pd.ExcelWriter(excel, engine="xlsxwriter") as writer:
                        item["dataframe"].to_excel(writer, index=False, sheet_name="Table")
                    st.download_button(
                        "Download this table Excel", excel.getvalue(),
                        file_name=f"table_p{item['page']}_{item['table']}.xlsx",
                    )
            elif feature == "Metadata":
                metadata = extract_metadata(pdf_path)
                st.json(metadata)
                st.download_button("Download metadata JSON",
                                   pd.Series(metadata).to_json(indent=2).encode(),
                                   file_name="metadata.json")
            elif feature == "Bookmarks":
                frame = pd.DataFrame(extract_bookmarks(pdf_path))
                st.dataframe(frame, use_container_width=True)
                st.download_button("Download bookmarks CSV", frame.to_csv(index=False).encode(),
                                   file_name="bookmarks.csv")
            elif feature == "Coordinates":
                mode = st.radio("Coordinate type", ["words", "blocks"], horizontal=True)
                frame = extract_text_coordinates(pdf_path, mode)
                st.dataframe(frame, use_container_width=True)
                st.download_button("Download CSV", frame.to_csv(index=False).encode(),
                                   file_name="coordinates.csv")
            elif feature == "Vector graphics":
                frame = extract_graphics(pdf_path)
                st.dataframe(frame, use_container_width=True)
                st.download_button("Download graphics CSV", frame.to_csv(index=False).encode(),
                                   file_name="graphics.csv")
            elif feature == "Annotations":
                frame = extract_annotations(pdf_path)
                st.dataframe(frame, use_container_width=True)
                st.download_button("Download annotations CSV", frame.to_csv(index=False).encode(),
                                   file_name="annotations.csv")
        except Exception as exc:
            st.error(str(exc))
