import streamlit as st
from pathlib import Path
from utils.file_handler import temporary_directory
from modules.manipulation.merge import merge_pdfs
from modules.manipulation.split import split_pdf, extract_selected_pages
from modules.manipulation.page_selection import remove_pages, reorder_pages
from modules.manipulation.rotate import rotate_pages
from modules.manipulation.crop import crop_pdf
from modules.manipulation.watermark import add_text_watermark
from modules.manipulation.security import protect_pdf
from modules.manipulation.compression import compress_pdf
from modules.manipulation.combine import combine_selected_pages
from modules.manipulation.watermark import add_image_watermark
import zipfile
from ui.components import record_uploads, render_page_header


def render_manipulation() -> None:
    render_page_header(
        "PDF Manipulation",
        "Merge, split, reorder, protect and refine PDF documents.",
        "edit_document",
    )
    operation = st.selectbox("Operation", [
        "Merge", "Combine selected pages", "Split", "Remove pages",
        "Selected pages", "Reorder", "Rotate", "Crop", "Text watermark",
        "Image watermark", "Security", "Compression",
    ])
    try:
        with temporary_directory() as directory:
            if operation == "Merge":
                uploads = st.file_uploader("Select PDFs", type=["pdf"], accept_multiple_files=True)
                record_uploads(uploads)
                if uploads and st.button("Merge PDFs"):
                    paths = []
                    for upload in uploads:
                        path = directory / upload.name
                        path.write_bytes(upload.getvalue())
                        paths.append(path)
                    output = directory / "merged.pdf"
                    merge_pdfs(paths, output)
                    st.download_button("Download merged PDF", output.read_bytes(), "merged.pdf")
            elif operation == "Combine selected pages":
                uploads = st.file_uploader(
                    "Select PDFs in output order", type=["pdf"],
                    accept_multiple_files=True, key="combine_selected_pdfs",
                )
                record_uploads(uploads)
                if uploads:
                    selections = [
                        st.text_input(f"Pages from {upload.name}", "1",
                                      key=f"combine_pages_{index}")
                        for index, upload in enumerate(uploads)
                    ]
                    if st.button("Combine selected pages"):
                        documents = []
                        for upload, selection in zip(uploads, selections):
                            source = directory / upload.name
                            source.write_bytes(upload.getvalue())
                            documents.append((source, selection))
                        output = directory / "combined_pages.pdf"
                        combine_selected_pages(documents, output)
                        st.download_button("Download combined PDF", output.read_bytes(),
                                           "combined_pages.pdf")
            else:
                upload = st.file_uploader("Upload PDF", type=["pdf"], key=f"manip_{operation}")
                record_uploads(upload)
                if upload:
                    path = directory / upload.name
                    path.write_bytes(upload.getvalue())
                    if operation in ("Split", "Selected pages", "Remove pages", "Reorder",
                                     "Rotate", "Crop", "Text watermark", "Security", "Compression"):
                        selection = st.text_input("Page selection (for example 1-3,5)", "1")
                    if operation == "Split" and st.button("Split into pages"):
                        outputs = split_pdf(path, directory / "split")
                        zip_path = directory / "split_pages.zip"
                        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
                            for item in outputs:
                                archive.write(item, item.name)
                        st.download_button("Download split pages", zip_path.read_bytes(),
                                           "split_pages.zip")
                    elif operation == "Selected pages" and st.button("Extract pages"):
                        output = directory / "selected.pdf"
                        extract_selected_pages(path, selection, output)
                        st.download_button("Download PDF", output.read_bytes(), "selected.pdf")
                    elif operation == "Remove pages" and st.button("Remove pages"):
                        output = directory / "removed.pdf"
                        remove_pages(path, selection, output)
                        st.download_button("Download PDF", output.read_bytes(), "removed.pdf")
                    elif operation == "Reorder" and st.button("Reorder pages"):
                        output = directory / "reordered.pdf"
                        reorder_pages(path, selection, output)
                        st.download_button("Download PDF", output.read_bytes(), "reordered.pdf")
                    elif operation == "Rotate":
                        degrees = st.selectbox("Degrees", [90, 180, 270])
                        if st.button("Rotate"):
                            output = directory / "rotated.pdf"
                            rotate_pages(path, selection, degrees, output)
                            st.download_button("Download PDF", output.read_bytes(), "rotated.pdf")
                    elif operation == "Crop":
                        left = st.number_input("Left", 0.0)
                        bottom = st.number_input("Bottom", 0.0)
                        right = st.number_input("Right", 612.0)
                        top = st.number_input("Top", 792.0)
                        if st.button("Crop"):
                            output = directory / "cropped.pdf"
                            crop_pdf(path, selection, left, bottom, right, top, output)
                            import pymupdf as fitz
                            with fitz.open(output) as preview:
                                st.image(preview[0].get_pixmap().tobytes("png"),
                                         caption="Cropped page preview")
                            st.download_button("Download PDF", output.read_bytes(), "cropped.pdf")
                    elif operation == "Text watermark":
                        text = st.text_input("Watermark text", "CONFIDENTIAL")
                        opacity = st.slider("Opacity", 0.1, 1.0, 0.35)
                        rotation = st.slider("Rotation", -180, 180, 45)
                        if st.button("Apply watermark"):
                            output = directory / "watermarked.pdf"
                            add_text_watermark(path, text, opacity, rotation, output, selection)
                            import pymupdf as fitz
                            with fitz.open(output) as preview:
                                st.image(preview[0].get_pixmap().tobytes("png"),
                                         caption="Watermarked page preview")
                            st.download_button("Download PDF", output.read_bytes(), "watermarked.pdf")
                    elif operation == "Image watermark":
                        image_upload = st.file_uploader(
                            "Watermark image", type=["png", "jpg", "jpeg"],
                            key="watermark_image_upload",
                        )
                        opacity = st.slider("Opacity", 0.1, 1.0, 0.35)
                        rotation = st.slider("Rotation", -180, 180, 0)
                        if image_upload and st.button("Apply image watermark"):
                            image_path = directory / image_upload.name
                            image_path.write_bytes(image_upload.getvalue())
                            output = directory / "watermarked.pdf"
                            add_image_watermark(
                                path, image_path, opacity, rotation, output, selection
                            )
                            st.download_button("Download PDF", output.read_bytes(),
                                               "watermarked.pdf")
                    elif operation == "Security":
                        password = st.text_input("Password", type="password")
                        allow_print = st.checkbox("Allow printing", True)
                        allow_copy = st.checkbox("Allow copying", True)
                        allow_modify = st.checkbox("Allow modification", True)
                        if st.button("Protect PDF"):
                            output = directory / "protected.pdf"
                            protect_pdf(path, password, output, allow_print, allow_copy, allow_modify)
                            st.download_button("Download protected PDF", output.read_bytes(),
                                               "protected.pdf")
                        st.caption("PDF permission restrictions are not strong DRM and may not be enforced by every reader.")
                    elif operation == "Compression":
                        if st.button("Compress"):
                            output = directory / "compressed.pdf"
                            result = compress_pdf(path, output)
                            st.metric("Compression", f"{result['compression_percent']}%")
                            st.download_button("Download compressed PDF", output.read_bytes(),
                                               "compressed.pdf")
    except Exception as exc:
        st.error(str(exc))
