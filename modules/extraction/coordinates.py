from pathlib import Path
import pymupdf as fitz
import pandas as pd
from utils.validators import validate_pdf_file


def extract_text_coordinates(pdf_path: str | Path, mode: str = "words") -> pd.DataFrame:
    path = validate_pdf_file(pdf_path)
    records = []
    with fitz.open(path) as document:
        for page_number, page in enumerate(document, start=1):
            if mode == "blocks":
                for block_index, block in enumerate(page.get_text("blocks")):
                    if len(block) >= 7:
                        records.append({
                            "page": page_number, "block": block_index, "x0": block[0],
                            "y0": block[1], "x1": block[2], "y1": block[3],
                            "text": block[4],
                        })
            else:
                for word_index, word in enumerate(page.get_text("words")):
                    records.append({
                        "page": page_number, "word": word_index, "x0": word[0],
                        "y0": word[1], "x1": word[2], "y1": word[3],
                        "text": word[4],
                    })
    return pd.DataFrame(records)
