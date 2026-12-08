from pathlib import Path

import numpy as np
import pytest

from config import EMBEDDING_CACHE_DIR
from modules.rag.chunking import chunk_documents, recursive_split
from modules.rag.embeddings import EmbeddingModel
from modules.rag.ingestion import ingest_pdf
from modules.rag.qa import answer_question
from modules.rag.retrieval import retrieve
from modules.rag.vector_store import FaissVectorStore
from modules.rag.citations import format_citations


MINILM_SNAPSHOT_CACHE = (
    Path(EMBEDDING_CACHE_DIR)
    / "models--sentence-transformers--all-MiniLM-L6-v2"
    / "snapshots"
)


class TinyEmbeddingModel:
    def __init__(self):
        self.vectors = {
            "water methodology river": [1.0, 0.0, 0.0],
            "battery energy storage": [0.0, 1.0, 0.0],
        }

    def _vector(self, text):
        lowered = text.lower()
        return self.vectors["water methodology river"] if any(
            word in lowered for word in ("water", "methodology", "river")
        ) else self.vectors["battery energy storage"]

    def embed_documents(self, texts):
        return [self._vector(text) for text in texts]

    def embed_query(self, text):
        return self._vector(text)


class RecordingLLM:
    def __init__(self):
        self.prompt = None

    def generate(self, prompt, system_prompt=None):
        self.prompt = prompt
        return "The study used river surveys [water-study.pdf, page 2]."


class IrrelevantStore:
    def search(self, query, top_k=5, document_names=None):
        return [{
            "text": "Battery storage details.",
            "metadata": {"document": "battery.pdf", "page": 9},
            "score": 0.05,
        }]


def test_chunk_overlap_and_page_metadata():
    source = "0123456789" * 30
    chunks = recursive_split(source, chunk_size=100, overlap=20)
    assert len(chunks) > 1
    assert chunks[0][-20:] == chunks[1][:20]
    chunked = chunk_documents([{"page": 4, "text": source}], "water-study.pdf", 100, 20)
    assert chunked
    assert all(chunk.metadata == {"document": "water-study.pdf", "page": 4}
               for chunk in chunked)


def test_ingestion_retrieval_persistence_and_document_filter(feature_pdf, tmp_path):
    pages = ingest_pdf(feature_pdf, use_ocr_fallback=False)
    assert pages and all("page" in page and page["text"] for page in pages)
    chunks = chunk_documents(pages, "feature_fixture.pdf", chunk_size=250, overlap=40)

    store = FaissVectorStore(TinyEmbeddingModel())
    store.add(
        ["River survey methodology and sampling.", "Battery energy storage results."],
        [
            {"document": "water-study.pdf", "page": 2},
            {"document": "battery-study.pdf", "page": 9},
        ],
    )
    results = store.search("What river methodology was used?", top_k=2)
    assert results[0]["metadata"] == {"document": "water-study.pdf", "page": 2}
    assert "River survey" in results[0]["text"]
    assert len(chunks) > 0
    assert retrieve(store, "river methodology", top_k=1)[0]["metadata"]["page"] == 2
    assert "water-study.pdf (page 2)" in format_citations(results)

    filtered = store.search("battery energy", top_k=2, document_names={"water-study.pdf"})
    assert filtered == []

    store.save(tmp_path / "index")
    loaded = FaissVectorStore(TinyEmbeddingModel())
    assert loaded.load(tmp_path / "index")
    assert loaded.search("river methodology", top_k=1)[0]["metadata"]["page"] == 2


def test_scanned_pdf_ingestion_uses_real_ocr_fallback(scanned_pdf):
    pages = ingest_pdf(scanned_pdf, use_ocr_fallback=True)
    assert len(pages) == 1
    assert pages[0]["page"] == 1
    assert "SCANNED QA TEXT 8391" in pages[0]["text"]


def test_embedding_wrapper_with_local_model_adapter():
    model = EmbeddingModel("test-local-model")

    class ModelAdapter:
        def encode(self, value, convert_to_numpy, show_progress_bar):
            if isinstance(value, str):
                return np.array([1.0, 0.0])
            return np.array([[1.0, 0.0] for _ in value])

    model._model = ModelAdapter()
    assert model.embed_documents(["one", "two"]) == [[1.0, 0.0], [1.0, 0.0]]
    assert model.embed_query("query") == [1.0, 0.0]


@pytest.mark.skipif(
    not MINILM_SNAPSHOT_CACHE.exists() or not any(MINILM_SNAPSHOT_CACHE.iterdir()),
    reason="The real all-MiniLM model is not cached locally",
)
def test_cached_minilm_embeddings_rank_faiss_results_and_preserve_sources():
    model = EmbeddingModel(cache_dir=EMBEDDING_CACHE_DIR, local_files_only=True)
    documents = [
        "Monthly river-water samples measured pollution levels at the field station.",
        "Lithium batteries store renewable electricity for the power grid.",
    ]
    vectors = model.embed_documents(documents)
    query_vector = model.embed_query("How were river water quality samples measured?")
    assert len(vectors) == 2
    assert all(len(vector) == 384 for vector in vectors)
    assert len(query_vector) == 384

    store = FaissVectorStore(model)
    store.add(
        documents,
        [
            {"document": "water-study.pdf", "page": 2},
            {"document": "energy-study.pdf", "page": 9},
        ],
    )
    results = store.search("How were river water quality samples measured?", top_k=1)
    assert len(results) == 1
    assert results[0]["metadata"] == {"document": "water-study.pdf", "page": 2}
    assert "river-water" in results[0]["text"]


def test_question_answering_citations_and_unknowns():
    store = FaissVectorStore(TinyEmbeddingModel())
    store.add(
        ["River survey methodology used repeated sampling."],
        [{"document": "water-study.pdf", "page": 2}],
    )
    llm = RecordingLLM()
    result = answer_question(store, llm, "Describe river methodology")
    assert "river methodology" in llm.prompt.lower()
    assert result["sources"][0]["metadata"]["document"] == "water-study.pdf"
    assert result["sources"][0]["metadata"]["page"] == 2
    assert "page 2" in result["answer"]

    untouched_llm = RecordingLLM()
    unknown = answer_question(IrrelevantStore(), untouched_llm, "What is in this PDF?")
    assert "unavailable" in unknown["answer"].lower()
    assert unknown["sources"] == []
    assert untouched_llm.prompt is None


def test_qa_appends_document_and_page_when_llm_omits_citation():
    class UncitedLLM:
        def generate(self, prompt, system_prompt=None):
            return "The study used repeated river sampling."

    store = FaissVectorStore(TinyEmbeddingModel())
    store.add(
        ["River survey methodology used repeated sampling."],
        [{"document": "water-study.pdf", "page": 2}],
    )
    result = answer_question(store, UncitedLLM(), "Describe river methodology")
    assert "water-study.pdf" in result["answer"]
    assert "page 2" in result["answer"]


def test_empty_collection_returns_no_sources():
    store = FaissVectorStore(TinyEmbeddingModel())
    llm = RecordingLLM()
    result = answer_question(store, llm, "Any question")
    assert result["sources"] == []
    assert "unavailable" in result["answer"].lower()
