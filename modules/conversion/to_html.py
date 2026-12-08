import base64
from html import escape
from pathlib import Path
import pymupdf as fitz
import pdfplumber
from utils.validators import validate_pdf_file
from utils.validators import parse_page_selection


def pdf_to_html(pdf_path: str | Path, output_path: str | Path,
                start_page: int | None = None, end_page: int | None = None,
                page_selection: str | None = None) -> Path:
    path = validate_pdf_file(pdf_path)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with fitz.open(path) as document, pdfplumber.open(path) as plumber_document:
        if page_selection:
            page_indices = parse_page_selection(page_selection, document.page_count)
        else:
            start = 0 if start_page is None else start_page
            end = document.page_count if end_page is None else end_page
            if start < 0 or end > document.page_count or start >= end:
                raise ValueError("Invalid zero-based start/end page selection")
            page_indices = list(range(start, end))
        sections = []
        for index in page_indices:
            page = document[index]
            svg = page.get_svg_image(text_as_path=False)
            encoded_svg = base64.b64encode(svg.encode("utf-8")).decode("ascii")
            sections.append(
                f'<section class="pdf-page" aria-labelledby="page-{index + 1}">'
                f'<h2 id="page-{index + 1}">Page {index + 1}</h2>'
                f'<img class="page-visual" src="data:image/svg+xml;base64,{encoded_svg}" '
                f'alt="Visual rendering of PDF page {index + 1}">'
                f'<details><summary>Accessible text and tables for page {index + 1}</summary>'
                f'<pre>{escape(page.get_text("text"))}</pre>'
            )
            table_page = plumber_document.pages[index]
            for table_number, table in enumerate(table_page.extract_tables() or [], start=1):
                if not table:
                    continue
                header = table[0]
                body = table[1:] if len(table) > 1 else []
                sections.append(
                    f'<table aria-label="Table {table_number} from page {index + 1}">'
                    '<thead><tr>'
                    + "".join(f"<th>{escape(str(value or ''))}</th>" for value in header)
                    + "</tr></thead><tbody>"
                    + "".join(
                        "<tr>" + "".join(
                            f"<td>{escape(str(value or ''))}</td>" for value in row
                        ) + "</tr>"
                        for row in body
                    )
                    + "</tbody></table>"
                )
            sections.append("</details></section>")
        title = escape(document.metadata.get("title") or path.stem)
    content = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 2rem auto; max-width: 1000px; padding: 0 1rem; }}
.pdf-page {{ border: 1px solid #d0d7de; border-radius: .5rem; margin: 1rem 0 2rem; padding: 1rem; }}
.page-visual {{ display: block; width: 100%; height: auto; }}
pre {{ white-space: pre-wrap; overflow-wrap: anywhere; }}
table {{ border-collapse: collapse; margin: 1rem 0; width: 100%; }}
th, td {{ border: 1px solid #d0d7de; padding: .45rem; text-align: left; }}
th {{ background: #eaf2f8; }}
</style>
</head>
<body>
<h1>{title}</h1>
{''.join(sections)}
</body>
</html>"""
    output.write_text(content, encoding="utf-8")
    return output
