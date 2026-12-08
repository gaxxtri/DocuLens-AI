def retrieve(store, query: str, top_k: int = 5,
             document_names: set[str] | None = None) -> list[dict]:
    if top_k < 1:
        raise ValueError("Top-K must be at least 1")
    return store.search(query, top_k=top_k, document_names=document_names)
