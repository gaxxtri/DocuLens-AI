from pathlib import Path
from modules.extraction.tables import extract_tables


def tables_to_csv(pdf_path: str | Path, output_path: str | Path,
                  page_selection: str | None = None) -> list[Path]:
    tables = extract_tables(pdf_path, page_selection)
    if not tables:
        raise ValueError("No tables were detected in the PDF")
    output = Path(output_path)
    output_paths = []
    for index, item in enumerate(tables, start=1):
        table_path = output if index == 1 else output.with_name(
            f"{output.stem}_{index}{output.suffix}"
        )
        item["dataframe"].to_csv(table_path, index=False)
        output_paths.append(table_path)
    return output_paths
