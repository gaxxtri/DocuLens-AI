from dataclasses import dataclass


@dataclass
class DocumentChunk:
    text: str
    metadata: dict


def recursive_split(text: str, chunk_size: int = 800, overlap: int = 150) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")
    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")
    chunks = []
    separators = ["\n\n", "\n", ". ", " ", ""]
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        split_at = end
        if end < len(text):
            segment = text[start:end]
            for separator in separators:
                if separator:
                    found = segment.rfind(separator)
                    if found > chunk_size // 2:
                        split_at = start + found + len(separator)
                        break
        chunk = text[start:split_at].strip()
        if chunk:
            chunks.append(chunk)
        if split_at >= len(text):
            break
        start = max(start + 1, split_at - overlap)
    return chunks


def chunk_documents(pages: list[dict], document_name: str,
                    chunk_size: int = 800, overlap: int = 150) -> list[DocumentChunk]:
    chunks = []
    for page in pages:
        for piece in recursive_split(page["text"], chunk_size, overlap):
            chunks.append(DocumentChunk(piece, {
                "document": document_name,
                "page": page["page"],
            }))
    return chunks
