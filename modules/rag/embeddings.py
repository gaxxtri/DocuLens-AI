from pathlib import Path
import os
from typing import Sequence

from config import EMBEDDING_CACHE_DIR


class EmbeddingModel:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
                 device: str | None = None,
                 cache_dir: str | Path = EMBEDDING_CACHE_DIR,
                 local_files_only: bool = False):
        self.model_name = model_name
        self.device = device
        self.cache_dir = Path(cache_dir).expanduser().resolve()
        self.local_files_only = local_files_only
        self._model = None

    def _load(self):
        if self._model is None:
            try:
                import torch
                from sentence_transformers import SentenceTransformer
                selected_device = self.device or (
                    "cuda" if torch.cuda.is_available() else "cpu"
                )
                self.cache_dir.mkdir(parents=True, exist_ok=True)
                self._model = SentenceTransformer(
                    self.model_name,
                    device=selected_device,
                    cache_folder=str(self.cache_dir),
                    local_files_only=self.local_files_only,
                )
            except Exception as exc:
                offline_hint = (
                    " The model is not cached; enable internet access or pre-download it."
                    if self.local_files_only else
                    " Check internet access and retry; Hugging Face downloads resume into "
                    "the configured cache."
                )
                raise RuntimeError(
                    f"Unable to load embedding model '{self.model_name}' into "
                    f"'{self.cache_dir}'.{offline_hint}"
                ) from exc
        return self._model

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        return self._load().encode(list(texts), convert_to_numpy=True,
                                   show_progress_bar=False).tolist()

    def embed_query(self, text: str) -> list[float]:
        if not text.strip():
            raise ValueError("Query text cannot be empty")
        return self._load().encode(text, convert_to_numpy=True,
                                   show_progress_bar=False).tolist()
