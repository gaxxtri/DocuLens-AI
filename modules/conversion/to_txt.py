from pathlib import Path
from modules.extraction.text import extract_text_pages
from utils.validators import parse_page_selection


def pdf_to_text(pdf_path: str | Path, output_path: str | Path,
                page_selection: str | None = None) -> Path:
    pages = extract_text_pages(pdf_path)
    if page_selection:
        selected = set(parse_page_selection(page_selection, len(pages)))
        pages = [page for index, page in enumerate(pages) if index in selected]
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "\n\n".join(f"--- Page {page['page']} ---\n{page['text']}" for page in pages),
        encoding="utf-8",
    )
    return output
