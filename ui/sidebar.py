import streamlit as st


SECTIONS = [
    "Dashboard", "PDF Extraction", "PDF Manipulation", "PDF Conversion",
    "OCR Processing", "Document Intelligence", "PDF Generation",
    "RAG Chat Assistant", "Settings", "About",
]

SECTION_ICONS = {
    "Dashboard": "dashboard",
    "PDF Extraction": "text_snippet",
    "PDF Manipulation": "edit_document",
    "PDF Conversion": "swap_horiz",
    "OCR Processing": "document_scanner",
    "Document Intelligence": "psychology",
    "PDF Generation": "note_add",
    "RAG Chat Assistant": "forum",
    "Settings": "settings",
    "About": "info",
}


def render_sidebar() -> str:
    st.sidebar.title("PDF Intelligence", anchor=False)
    st.sidebar.caption("Your document workspace")
    return st.sidebar.radio(
        "Navigation",
        SECTIONS,
        format_func=lambda section: (
            f":material/{SECTION_ICONS[section]}: {section}"
        ),
        key="app_navigation",
    )
