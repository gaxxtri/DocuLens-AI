from datetime import datetime
from pathlib import Path
from typing import Any

import streamlit as st


def render_page_header(title: str, description: str, icon: str) -> None:
    st.title(title, icon=f":material/{icon}:")
    st.caption(description)


def record_uploads(uploads: Any) -> None:
    if not uploads:
        return
    files = uploads if isinstance(uploads, (list, tuple)) else [uploads]
    documents = st.session_state.setdefault("uploaded_documents", [])
    for upload in files:
        name = getattr(upload, "name", None)
        if not name or Path(name).suffix.lower() != ".pdf":
            continue
        documents[:] = [document for document in documents if document["name"] != name]
        documents.append({
            "name": name,
            "size": getattr(upload, "size", 0),
            "updated_at": datetime.now().strftime("%b %d, %H:%M"),
        })
    del documents[:-20]


def set_navigation(section: str) -> None:
    st.session_state["app_navigation"] = section
