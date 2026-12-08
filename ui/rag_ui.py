import streamlit as st
from config import (
    EMBEDDING_CACHE_DIR,
    EMBEDDING_MODEL,
    OLLAMA_HOST,
    OLLAMA_MODEL,
)
from modules.rag.ingestion import ingest_pdf
from modules.rag.chunking import chunk_documents
from modules.rag.embeddings import EmbeddingModel
from modules.rag.vector_store import FaissVectorStore
from modules.rag.qa import answer_question
from modules.rag.llm import OllamaLLM
from utils.file_handler import temporary_directory
from ui.components import record_uploads, render_page_header


@st.cache_resource(show_spinner=False)
def load_embedding_model(model_name: str, cache_dir: str) -> EmbeddingModel:
    return EmbeddingModel(model_name, cache_dir=cache_dir)


def render_rag() -> None:
    render_page_header(
        "RAG Chat Assistant",
        "Ask questions grounded in your indexed documents, with source citations.",
        "forum",
    )
    if "rag_store" not in st.session_state:
        st.session_state.rag_store = None
    if "rag_history" not in st.session_state:
        st.session_state.rag_history = []

    with st.sidebar.expander("RAG configuration", expanded=False):
        chunk_size = st.slider("Chunk size", 300, 1500, 800, 50)
        overlap = st.slider("Chunk overlap", 0, 400, 150, 25)
        top_k = st.slider("Top-K", 1, 10, 5)

    with st.container(border=True):
        st.subheader("Build your document collection", anchor=False)
        uploads = st.file_uploader(
            "Upload PDF documents",
            type=["pdf"],
            accept_multiple_files=True,
            key="rag_pdf_upload",
        )
        record_uploads(uploads)
        if uploads and st.button(
            "Build document collection",
            type="primary",
            icon=":material/database:",
        ):
            try:
                with temporary_directory() as directory:
                    all_chunks = []
                    for upload in uploads:
                        pdf_path = directory / upload.name
                        pdf_path.write_bytes(upload.getvalue())
                        pages = ingest_pdf(pdf_path)
                        all_chunks.extend(
                            chunk_documents(pages, upload.name, chunk_size, overlap)
                        )
                if not all_chunks:
                    st.warning("No readable text was found in the uploaded PDFs.")
                else:
                    with st.spinner("Loading the local embedding model..."):
                        embeddings = load_embedding_model(
                            EMBEDDING_MODEL, str(EMBEDDING_CACHE_DIR)
                        )
                        store = FaissVectorStore(embeddings)
                        store.add(
                            [chunk.text for chunk in all_chunks],
                            [chunk.metadata for chunk in all_chunks],
                        )
                        st.session_state.rag_store = store
                        st.session_state.rag_documents = [
                            upload.name for upload in uploads
                        ]
                        st.success(f"Indexed {len(all_chunks)} text chunks.")
            except Exception as exc:
                st.error(str(exc))

    if st.session_state.rag_store:
        documents = st.session_state.get("rag_documents", [])
        store = st.session_state.rag_store
        collection, indexed, model = st.columns(3)
        collection.metric("Collection documents", len(documents), border=True)
        indexed.metric("Indexed text chunks", len(store.texts), border=True)
        model.metric("Embedding model", "Ready", border=True)
        selected = st.multiselect("Question scope", documents, default=documents)
        llm = OllamaLLM(OLLAMA_MODEL, OLLAMA_HOST)
        reachable, status = llm.check_installation()
        st.caption(f"Model: {OLLAMA_MODEL} · {status}")
        model_ready = False
        if reachable:
            try:
                available_models = llm.list_models()
                if available_models:
                    preferred = next(
                        (index for index, name in enumerate(available_models)
                         if name == OLLAMA_MODEL or name.split(":")[0] == OLLAMA_MODEL),
                        0,
                    )
                    selected_model = st.selectbox(
                        "Ollama model", available_models, index=preferred
                    )
                    llm = OllamaLLM(selected_model, OLLAMA_HOST)
                    model_ready = True
                else:
                    st.warning("Ollama is running but no models are installed. Run `ollama pull llama3.2`.")
            except Exception as exc:
                st.error(f"Could not list Ollama models: {exc}")
        question = st.chat_input("Ask a question about the uploaded PDFs")
        if question:
            if not reachable or not model_ready:
                st.error("Start Ollama and install a supported local model before asking questions.")
            else:
                try:
                    result = answer_question(
                        st.session_state.rag_store, llm, question, top_k,
                        document_names=set(selected),
                    )
                    st.session_state.rag_history.append({
                        "question": question,
                        "answer": result["answer"],
                        "sources": result["sources"],
                    })
                except Exception as exc:
                    st.error(f"Unable to answer the question: {exc}")

    for item in st.session_state.rag_history:
        with st.chat_message("user", avatar=":material/person:"):
            st.write(item["question"])
        with st.chat_message("assistant", avatar=":material/auto_awesome:"):
            st.write(item["answer"])
            if item["sources"]:
                with st.expander("Sources and retrieved context"):
                    for source in item["sources"]:
                        metadata = source["metadata"]
                        st.markdown(
                            f"**{metadata.get('document')} — page {metadata.get('page')}** "
                            f"(score {source['score']:.3f})"
                        )
                        st.text(source["text"])

    if st.session_state.rag_history:
        history_text = "\n\n".join(
            f"Question: {item['question']}\nAnswer: {item['answer']}"
            for item in st.session_state.rag_history
        )
        st.download_button("Download answer history", history_text.encode(), "chat_history.txt")
        if st.button("Clear chat"):
            st.session_state.rag_history = []
            st.rerun()
