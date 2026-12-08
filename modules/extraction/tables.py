from pathlib import Path
import pdfplumber
import pandas as pd
from utils.validators import parse_page_selection, validate_pdf_file


def extract_tables(pdf_path: str | Path,
                   page_selection: str | None = None) -> list[dict]:
    path = validate_pdf_file(pdf_path)
    tables = []
    with pdfplumber.open(path) as pdf:
        selected_pages = (
            set(parse_page_selection(page_selection, len(pdf.pages)))
            if page_selection else None
        )
        for page_number, page in enumerate(pdf.pages, start=1):
            if selected_pages is not None and page_number - 1 not in selected_pages:
                continue
            for table_index, table in enumerate(page.extract_tables() or [], start=1):
                if not table:
                    continue
                header = table[0]
                rows = table[1:] if len(table) > 1 else []
                df = pd.DataFrame(rows, columns=header)
                tables.append({"page": page_number, "table": table_index, "dataframe": df})
    return tables
