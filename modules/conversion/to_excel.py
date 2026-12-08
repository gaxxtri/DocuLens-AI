from pathlib import Path
import pandas as pd
from modules.extraction.tables import extract_tables


def tables_to_excel(pdf_path: str | Path, output_path: str | Path,
                    page_selection: str | None = None) -> Path:
    output = Path(output_path)
    tables = extract_tables(pdf_path, page_selection)
    if not tables:
        raise ValueError("No tables were detected in the PDF")
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        for index, item in enumerate(tables, start=1):
            item["dataframe"].to_excel(writer, sheet_name=f"Table_{index}_Page_{item['page']}"[:31],
                                       index=False)
    return output
