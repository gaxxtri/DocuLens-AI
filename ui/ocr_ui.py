from __future__ import annotations

import streamlit as st
from config import HANDWRITING_MODEL, MODEL_CACHE_DIR
from modules.ocr.printed_text import ocr_image, ocr_pdf
from modules.ocr.scanned_pdf import detect_scanned_pages
from utils.file_handler import temporary_directory
from ui.components import record_uploads, render_page_header


@st.cache_resource(show_spinner=False)
def load_handwriting_recognizer(model_name: str, cache_dir: str) -> TrOCRHandwritingRecognizer:
    from modules.ocr.handwritten_text import TrOCRHandwritingRecognizer

    return TrOCRHandwritingRecognizer(model_name, cache_dir=cache_dir)


def render_ocr() -> None:
    render_page_header(
        "OCR Processing",
        "Recognize printed, scanned and handwritten text from documents.",
        "document_scanner",
    )
    mode = st.radio("OCR mode", ["Printed text", "Scanned PDF", "Handwritten text"], horizontal=True)
    uploaded = st.file_uploader("Upload PDF or image", type=["pdf", "png", "jpg", "jpeg"])
    record_uploads(uploaded)
    if not uploaded:
        return
    try:
        with temporary_directory() as directory:
            path = directory / uploaded.name
            path.write_bytes(uploaded.getvalue())
            if mode == "Printed text" and uploaded.name.lower().endswith(".pdf"):
                dpi = st.slider("Rendering DPI", 100, 300, 200)
                if st.button("Run OCR"):
                    results = ocr_pdf(path, dpi=dpi)
                    text = "\n\n".join(f"Page {item['page']}:\n{item['text']}" for item in results)
                    st.text(text)
                    for item in results:
                        if item["confidence"] is not None:
                            st.caption(
                                f"Page {item['page']}: mean word confidence "
                                f"{item['confidence']:.1f}/100 "
                                f"({item['recognized_words']} recognized words)."
                            )
                    st.download_button("Download OCR text", text.encode(), "ocr_output.txt")
            elif mode == "Printed text":
                if st.button("Run OCR"):
                    result = ocr_image(path, include_confidence=True)
                    st.text(result["text"])
                    if result["confidence"] is not None:
                        st.caption(
                            f"Mean word confidence {result['confidence']:.1f}/100 "
                            f"({result['recognized_words']} recognized words)."
                        )
                    st.download_button(
                        "Download OCR text", result["text"].encode(), "ocr_output.txt"
                    )
            elif mode == "Scanned PDF" and uploaded.name.lower().endswith(".pdf"):
                pages = detect_scanned_pages(path)
                st.write("Detected scanned/image-based pages:" + (", ".join(map(str, pages)) if pages else " None"))
            else:
                if st.button("Recognize handwriting"):
                    try:
                        from modules.ocr.handwritten_text import recognize_handwriting_pdf

                        recognizer = load_handwriting_recognizer(
                            HANDWRITING_MODEL, str(MODEL_CACHE_DIR / "handwriting")
                        )
                        with st.spinner(
                            f"Loading {HANDWRITING_MODEL} locally and recognizing handwriting..."
                        ):
                            if uploaded.name.lower().endswith(".pdf"):
                                results = recognize_handwriting_pdf(path, recognizer=recognizer)
                                text = "\n\n".join(
                                    f"Page {item['page']}:\n{item['text']}" for item in results
                                )
                                st.text_area("Recognized handwriting", text, height=300)
                                for item in results:
                                    for warning in item["warnings"]:
                                        st.warning(f"Page {item['page']}: {warning}")
                            else:
                                from PIL import Image
                                with Image.open(path) as image:
                                    result = recognizer.recognize_image(image)
                                text = result["text"]
                                st.text_area("Recognized handwriting", text, height=200)
                                for warning in result["warnings"]:
                                    st.warning(warning)
                            st.caption(
                                "TrOCR is a line-level handwriting model. "
                                "Confidence is not calibrated; review the output."
                            )
                            st.download_button(
                                "Download recognized text", text.encode(),
                                "handwriting_ocr.txt",
                            )
                    except Exception as exc:
                        st.error(str(exc))
    except Exception as exc:
        st.error(str(exc))
