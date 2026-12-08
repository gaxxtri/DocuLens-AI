SYSTEM_PROMPT = (
    "You are a document question-answering assistant. Answer questions using only "
    "the information contained in the retrieved document context. Do not invent "
    "facts or references. If the answer cannot be found in the provided documents, "
    "clearly state that the information is unavailable. Cite the source document "
    "and page number for every important factual claim."
)
MIN_RELEVANCE_SCORE = 0.25


def answer_question(store, llm, question: str, top_k: int = 5,
                   document_names: set[str] | None = None,
                   min_score: float = MIN_RELEVANCE_SCORE) -> dict:
    results = store.search(question, top_k=top_k, document_names=document_names)
    results = [item for item in results if item.get("score", 0.0) >= min_score]
    if not results:
        return {
            "answer": "The information is unavailable in the uploaded documents.",
            "sources": [],
        }
    context_parts = []
    for index, item in enumerate(results, start=1):
        metadata = item["metadata"]
        context_parts.append(
            f"[Source {index}] Document: {metadata.get('document')} "
            f"Page: {metadata.get('page')}\n{item['text']}"
        )
    prompt = (
        "Retrieved document context:\n\n"
        + "\n\n".join(context_parts)
        + f"\n\nQuestion: {question}\nAnswer:"
    )
    answer = llm.generate(prompt, system_prompt=SYSTEM_PROMPT)
    missing_citations = []
    answer_lower = answer.casefold()
    for index, item in enumerate(results, start=1):
        metadata = item["metadata"]
        document = str(metadata.get("document") or "Unknown document")
        page = metadata.get("page")
        page_label = f"page {page}" if page is not None else ""
        if document.casefold() in answer_lower and (
            not page_label or page_label in answer_lower
        ):
            continue
        citation = f"{document}, {page_label}" if page_label else document
        missing_citations.append(f"[{index}] {citation}")
    if missing_citations:
        answer = f"{answer.rstrip()}\n\nSources: {'; '.join(missing_citations)}"
    return {"answer": answer, "sources": results}
