import os

import pytest

from config import EMBEDDING_CACHE_DIR, OLLAMA_HOST, OLLAMA_MODEL
from modules.rag.embeddings import EmbeddingModel
from modules.rag.llm import OllamaLLM
from modules.rag.qa import answer_question
from modules.rag.vector_store import FaissVectorStore


@pytest.mark.skipif(
    os.getenv("PDF_APP_RUN_LIVE_OLLAMA") != "1",
    reason="Set PDF_APP_RUN_LIVE_OLLAMA=1 to run live local Ollama inference",
)
def test_live_ollama_answers_with_citations_and_refuses_unknowns():
    llm = OllamaLLM(OLLAMA_MODEL, OLLAMA_HOST)
    reachable, message = llm.check_installation()
    assert reachable, message
    available, models = llm.check_model_available()
    assert available, f"Configured model {OLLAMA_MODEL!r} is not installed: {models}"

    embeddings = EmbeddingModel(
        cache_dir=EMBEDDING_CACHE_DIR,
        local_files_only=True,
    )
    store = FaissVectorStore(embeddings)
    store.add(
        ["Invoice INV-2048 has a total amount of 150.00 USD."],
        [{"document": "invoice_fixture.pdf", "page": 1}],
    )
    class CountingLLM:
        def __init__(self):
            self.calls = 0

        def generate(self, prompt, system_prompt=None):
            self.calls += 1
            return llm.generate(prompt, system_prompt=system_prompt)

    counting_llm = CountingLLM()
    answer = answer_question(
        store, counting_llm, "What is the total amount on the invoice?"
    )
    assert "150" in answer["answer"]
    assert answer["sources"][0]["metadata"] == {
        "document": "invoice_fixture.pdf",
        "page": 1,
    }
    assert "invoice_fixture.pdf" in answer["answer"]

    unknown = answer_question(
        store, counting_llm, "What is the astronaut's favorite planet?"
    )
    assert unknown["sources"] == []
    assert "unavailable" in unknown["answer"].lower()
    assert counting_llm.calls == 1
