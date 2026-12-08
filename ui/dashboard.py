from pathlib import Path

import streamlit as st

from config import EMBEDDING_CACHE_DIR, EMBEDDING_MODEL, OLLAMA_HOST, OLLAMA_MODEL
from modules.extraction.text import extract_text_pages
from modules.ocr.printed_text import tesseract_available
from modules.rag.llm import OllamaLLM
from ui.components import record_uploads, render_page_header, set_navigation
from utils.file_handler import temporary_directory


FEATURES = [
    ("PDF Extraction", "text_snippet", "Text, tables, links and metadata"),
    ("PDF Manipulation", "edit_document", "Merge, split, rotate and protect"),
    ("PDF Conversion", "swap_horiz", "Export to DOCX, Excel, CSV and more"),
    ("OCR Processing", "document_scanner", "Recognize printed and handwritten text"),
    ("Document Intelligence", "psychology", "Review structured invoice and receipt data"),
    ("PDF Generation", "note_add", "Create reports, invoices and forms"),
    ("RAG Chat Assistant", "forum", "Ask grounded questions across your PDFs"),
]


def _embedding_model_cached() -> bool:
    model_directory = EMBEDDING_CACHE_DIR / (
        f"models--{EMBEDDING_MODEL.replace('/', '--')}"
    )
    snapshots = model_directory / "snapshots"
    return snapshots.is_dir() and any(snapshots.iterdir())


def _render_system_status() -> tuple[bool, bool, bool, bool, int]:
    ocr_ready = tesseract_available()
    ollama_ready, _ = OllamaLLM(OLLAMA_MODEL, OLLAMA_HOST).check_installation(
        timeout=0.4
    )
    embeddings_ready = _embedding_model_cached()
    rag_store = st.session_state.get("rag_store")
    rag_ready = rag_store is not None
    chunk_count = len(getattr(rag_store, "texts", [])) if rag_store else 0

    statuses = [
        ("OCR", "Ready" if ocr_ready else "Unavailable",
         "Tesseract is configured" if ocr_ready else "Install Tesseract to enable OCR"),
        ("Ollama", "Connected" if ollama_ready else "Offline",
         f"Local model: {OLLAMA_MODEL}"),
        ("Embeddings", "Model cached" if embeddings_ready else "Not cached",
         EMBEDDING_MODEL),
        ("RAG collection", "Indexed" if rag_ready else "Not indexed",
         f"{chunk_count} text chunks"),
    ]
    with st.grid("auto", min_column_width=190, gap="medium"):
        for name, state, details in statuses:
            with st.container(border=True):
                st.markdown(f"**{name}**")
                st.markdown(f":material/circle: {state}")
                st.caption(details)
    return ocr_ready, ollama_ready, embeddings_ready, rag_ready, chunk_count


def _render_quick_extraction(upload) -> None:
    record_uploads(upload)
    result = st.session_state.get("dashboard_extraction")
    if result and result["name"] != upload.name:
        st.session_state.pop("dashboard_extraction", None)

    if st.button(
        "Extract text",
        type="primary",
        icon=":material/text_snippet:",
        key="dashboard_extract_text",
    ):
        try:
            with temporary_directory() as directory:
                path = directory / Path(upload.name).name
                path.write_bytes(upload.getvalue())
                pages = extract_text_pages(path)
            text = "\n\n".join(
                f"Page {page['page']}:\n{page['text']}" for page in pages
            )
            st.session_state.dashboard_extraction = {
                "name": upload.name,
                "text": text,
            }
        except Exception as exc:
            st.error(f"Could not extract text from this PDF: {exc}")

    result = st.session_state.get("dashboard_extraction")
    if result and result["name"] == upload.name:
        st.text_area("Extracted text preview", result["text"], height=220)
        st.download_button(
            "Download TXT",
            result["text"].encode("utf-8"),
            file_name=f"{Path(upload.name).stem}.txt",
            icon=":material/download:",
        )


def render_dashboard() -> None:
    render_page_header(
        "PDF Intelligence Platform",
        "Welcome back. Your private workspace for turning PDFs into useful information.",
        "dashboard",
    )

    with st.container(border=True):
        st.subheader("Start with a PDF", anchor=False)
        st.caption("Drop a document here for a quick text extraction, or choose a module below.")
        upload = st.file_uploader(
            "Upload a PDF for quick text extraction",
            type=["pdf"],
            key="dashboard_pdf",
        )
        if upload:
            _render_quick_extraction(upload)

    ocr_ready, ollama_ready, embeddings_ready, rag_ready, chunk_count = (
        _render_system_status()
    )
    documents = st.session_state.get("uploaded_documents", [])
    rag_documents = st.session_state.get("rag_documents", [])
    st.subheader("Workspace overview", anchor=False)
    with st.grid("auto", min_column_width=190, gap="medium"):
        st.metric("PDFs this session", len(documents), border=True)
        st.metric("Indexed documents", len(rag_documents), border=True)
        st.metric("Indexed text chunks", chunk_count, border=True)
        st.metric(
            "Ready components",
            f"{sum((ocr_ready, ollama_ready, embeddings_ready, rag_ready))} / 4",
            border=True,
        )

    st.subheader("Your workspace", anchor=False)
    with st.grid("auto", min_column_width=220, gap="medium"):
        for section, icon, description in FEATURES:
            with st.container(border=True):
                st.markdown(f":material/{icon}: **{section}**")
                st.caption(description)
                st.button(
                    "Open module",
                    key=f"dashboard_open_{section}",
                    icon=":material/arrow_forward:",
                    type="tertiary",
                    on_click=set_navigation,
                    args=(section,),
                    width="stretch",
                )

    st.subheader("Recent documents", anchor=False)
    if documents:
        for document in reversed(documents[-5:]):
            with st.container(border=True):
                left, right = st.columns([3, 1])
                with left:
                    st.markdown(f":material/description: **{document['name']}**")
                with right:
                    st.caption(document["updated_at"])
    else:
        st.caption("Documents you upload in this session will appear here.")
