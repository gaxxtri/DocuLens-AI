from pathlib import Path
from typing import Sequence
import numpy as np
import faiss


class FaissVectorStore:
    def __init__(self, embedding_model, dimension: int | None = None):
        self.embedding_model = embedding_model
        self.index = None
        self.texts: list[str] = []
        self.metadatas: list[dict] = []
        self.dimension = dimension

    def add(self, texts: Sequence[str], metadatas: Sequence[dict]) -> None:
        if len(texts) != len(metadatas):
            raise ValueError("Each document text must have exactly one metadata record")
        if not texts:
            raise ValueError("At least one document text is required")
        embeddings = np.asarray(self.embedding_model.embed_documents(texts), dtype="float32")
        if embeddings.ndim != 2 or embeddings.shape[0] == 0:
            raise ValueError("No embeddings were generated")
        if self.index is None:
            self.dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatIP(self.dimension)
        elif embeddings.shape[1] != self.dimension:
            raise ValueError(
                f"Embedding dimension {embeddings.shape[1]} does not match index dimension "
                f"{self.dimension}"
            )
        faiss.normalize_L2(embeddings)
        self.index.add(embeddings)
        self.texts.extend(texts)
        self.metadatas.extend(metadatas)

    def search(self, query: str, top_k: int = 5,
               document_names: set[str] | None = None,
               min_score: float = 0.25) -> list[dict]:
        if top_k < 1:
            raise ValueError("Top-K must be at least 1")
        if not query.strip():
            raise ValueError("Query cannot be empty")
        if self.index is None or not self.texts:
            return []
        query_embedding = np.asarray([self.embedding_model.embed_query(query)], dtype="float32")
        faiss.normalize_L2(query_embedding)
        candidate_count = len(self.texts) if document_names is not None else min(
            max(top_k * 5, top_k), len(self.texts)
        )
        scores, indices = self.index.search(query_embedding, candidate_count)
        results = []
        for score, index in zip(scores[0], indices[0]):
            if index < 0:
                continue
            metadata = self.metadatas[index]
            if document_names is not None and metadata.get("document") not in document_names:
                continue
            if float(score) < min_score:
                continue
            results.append({
                "text": self.texts[index],
                "metadata": metadata,
                "score": float(score),
            })
            if len(results) >= top_k:
                break
        return results

    def save(self, directory: str | Path) -> None:
        destination = Path(directory)
        destination.mkdir(parents=True, exist_ok=True)
        if self.index is None:
            return
        faiss.write_index(self.index, str(destination / "index.faiss"))
        import json
        (destination / "texts.json").write_text(json.dumps(self.texts, ensure_ascii=False), encoding="utf-8")
        (destination / "metadatas.json").write_text(json.dumps(self.metadatas, ensure_ascii=False), encoding="utf-8")

    def load(self, directory: str | Path) -> bool:
        destination = Path(directory)
        index_path = destination / "index.faiss"
        if not index_path.exists():
            return False
        import json
        self.index = faiss.read_index(str(index_path))
        self.texts = json.loads((destination / "texts.json").read_text(encoding="utf-8"))
        self.metadatas = json.loads((destination / "metadatas.json").read_text(encoding="utf-8"))
        return True
