from pathlib import Path

from modules.extraction.text import extract_text_pages


def extract_document_text(pdf_path: str | Path) -> tuple[str, list[str]]:
    pages = extract_text_pages(pdf_path)
    pages_by_number = {page["page"]: page["text"] for page in pages}
    empty_pages = [
        page["page"] for page in pages if not page["text"].strip()
    ]
    warnings = []

    if empty_pages:
        from modules.ocr.printed_text import ocr_pdf

        try:
            recognized_pages = ocr_pdf(pdf_path, dpi=300)
        except RuntimeError as exc:
            warnings.append(
                f"OCR could not read scanned page(s) {', '.join(map(str, empty_pages))}: {exc}"
            )
        else:
            results_by_page = {
                result["page"]: result for result in recognized_pages
            }
            for page_number in empty_pages:
                result = results_by_page.get(page_number, {})
                recognized_text = result.get("text", "").strip()
                if recognized_text:
                    pages_by_number[page_number] = recognized_text
                    warnings.append(
                        f"Page {page_number} was read with OCR; verify recognized values."
                    )
                else:
                    warnings.append(
                        f"No text was recognized on page {page_number}; enter its fields manually."
                    )
                confidence = result.get("confidence")
                if confidence is not None and confidence < 70:
                    warnings.append(
                        f"Page {page_number} OCR confidence was {confidence:.1f}/100; "
                        "carefully verify all extracted values."
                    )

    text = "\n\n".join(
        f"--- Page {page['page']} ---\n{pages_by_number[page['page']]}"
        for page in pages
    )
    return text, warnings
