from modules.rag.chunking import recursive_split, chunk_documents
from modules.rag.qa import answer_question


def test_chunking():
    text = "alpha " * 300
    chunks = recursive_split(text, 800, 150)
    assert chunks
    assert len(chunk_documents([{"page": 1, "text": text}], "test.pdf", 800, 150)) > 0


class MockEmbeddings:
    def embed_documents(self, texts):
        return [[float(len(text)), 1.0] for text in texts]

    def embed_query(self, text):
        return [float(len(text)), 1.0]


class MockStore:
    def search(self, question, top_k=5, document_names=None):
        return [{
            "text": "The project methodology uses field surveys.",
            "metadata": {"document": "paper.pdf", "page": 3},
            "score": 0.95,
        }]


class MockLLM:
    def generate(self, prompt, system_prompt=None):
        return "Field surveys [paper.pdf, page 3]"


def test_mock_answer_generation():
    result = answer_question(MockStore(), MockLLM(), "What methodology was used?")
    assert "Field surveys" in result["answer"]
    assert result["sources"][0]["metadata"]["page"] == 3
