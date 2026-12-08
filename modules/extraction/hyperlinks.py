from pathlib import Path
import pymupdf as fitz
import pandas as pd
from utils.validators import validate_pdf_file


def extract_hyperlinks(pdf_path: str | Path) -> pd.DataFrame:
    path = validate_pdf_file(pdf_path)
    links = []
    with fitz.open(path) as document:
        for page_number, page in enumerate(document, start=1):
            for link in page.get_links():
                links.append({
                    "page": page_number,
                    "kind": link.get("kind"),
                    "uri": link.get("uri", ""),
                    "page_destination": link.get("page"),
                    "x0": link["from"].x0,
                    "y0": link["from"].y0,
                    "x1": link["from"].x1,
                    "y1": link["from"].y1,
                })
    return pd.DataFrame(links)
