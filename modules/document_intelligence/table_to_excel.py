from pathlib import Path
from modules.conversion.to_excel import tables_to_excel


def export_document_tables(pdf_path: str | Path, output_path: str | Path) -> Path:
    return tables_to_excel(pdf_path, output_path)
