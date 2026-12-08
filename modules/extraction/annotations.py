from pathlib import Path
import pymupdf as fitz
import pandas as pd
from utils.validators import validate_pdf_file


def extract_annotations(pdf_path: str | Path) -> pd.DataFrame:
    path = validate_pdf_file(pdf_path)
    records = []
    with fitz.open(path) as document:
        for page_number, page in enumerate(document, start=1):
            for annotation_index, annotation in enumerate(page.annots() or [], start=1):
                rect = annotation.rect
                records.append({
                    "page": page_number,
                    "annotation": annotation_index,
                    "type": annotation.type[1],
                    "author": annotation.info.get("title", ""),
                    "content": annotation.info.get("content", ""),
                    "subject": annotation.info.get("subject", ""),
                    "x0": rect.x0, "y0": rect.y0, "x1": rect.x1, "y1": rect.y1,
                })
    return pd.DataFrame(records)
