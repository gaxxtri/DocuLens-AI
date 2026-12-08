from pathlib import Path
import pymupdf as fitz
import pandas as pd
from utils.validators import validate_pdf_file


def extract_graphics(pdf_path: str | Path) -> pd.DataFrame:
    path = validate_pdf_file(pdf_path)
    records = []
    with fitz.open(path) as document:
        for page_number, page in enumerate(document, start=1):
            for drawing_index, drawing in enumerate(page.get_drawings(), start=1):
                rect = drawing.get("rect")
                operations = sorted({item[0] for item in drawing.get("items", [])})
                primitive_names = {
                    "l": "line",
                    "re": "rectangle",
                    "c": "curve",
                    "qu": "quadrilateral",
                }
                primitive_types = sorted({primitive_names.get(op, "path") for op in operations})
                drawing_type = (
                    primitive_types[0] if len(primitive_types) == 1
                    else "mixed" if primitive_types else "unknown"
                )
                records.append({
                    "page": page_number,
                    "drawing": drawing_index,
                    "type": drawing_type,
                    "operations": operations,
                    "color": drawing.get("color"),
                    "fill": drawing.get("fill"),
                    "width": drawing.get("width"),
                    "x0": rect.x0 if rect else None,
                    "y0": rect.y0 if rect else None,
                    "x1": rect.x1 if rect else None,
                    "y1": rect.y1 if rect else None,
                })
    return pd.DataFrame(records)
