from io import BytesIO
from pathlib import Path
import pymupdf as fitz
from pdf2docx import Converter
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Inches
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from utils.validators import validate_pdf_file
from utils.validators import parse_page_selection


def pdf_to_docx(pdf_path: str | Path, output_path: str | Path,
                start_page: int = 0, end_page: int | None = None,
                page_selection: str | None = None) -> Path:
    path = validate_pdf_file(pdf_path)
    output = Path(output_path)
    if output.resolve() == path.resolve():
        raise ValueError("Output path must not overwrite the source PDF")
    output.parent.mkdir(parents=True, exist_ok=True)
    with fitz.open(path) as source_document:
        page_count = source_document.page_count
    converter = Converter(str(path))
    try:
        if page_selection:
            page_indices = parse_page_selection(page_selection, page_count)
            converter.convert(
                str(output),
                pages=page_indices,
            )
        else:
            page_end = end_page if end_page is not None else page_count
            page_indices = list(range(start_page, page_end))
            converter.convert(str(output), start=start_page, end=end_page)
    finally:
        converter.close()
    _refine_docx(output, path, page_indices)
    return output


def _refine_docx(path: Path, source_pdf: Path, page_indices: list[int]) -> None:
    document = Document(path)
    document.core_properties.title = path.stem.replace("_", " ")
    _restore_page_breaks(document, source_pdf, page_indices)
    if not document.inline_shapes:
        _append_source_images(document, source_pdf, page_indices)
    for section in document.sections:
        section.top_margin = min(section.top_margin, 720000)
        section.bottom_margin = min(section.bottom_margin, 720000)
    for paragraph in document.paragraphs:
        paragraph.paragraph_format.widow_control = True
        if paragraph.style.name.startswith("Heading"):
            paragraph.paragraph_format.keep_with_next = True
    for table in document.tables:
        try:
            table.style = "Light Shading Accent 1"
        except KeyError:
            table.style = "Table Grid"
        for row in table.rows:
            row.height = None
            for cell in row.cells:
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    document.save(path)


def _restore_page_breaks(
    document: Document, source_pdf: Path, page_indices: list[int]
) -> None:
    body = document._element.body
    children = list(body.iterchildren())
    search_from = 0
    with fitz.open(source_pdf) as pdf:
        page_texts = [pdf[index].get_text("text") for index in page_indices]

    for page_text in page_texts[1:]:
        marker = next(
            (line.strip() for line in page_text.splitlines() if line.strip()),
            "",
        )
        if not marker:
            continue
        marker = " ".join(marker.split()).casefold()
        for index in range(search_from, len(children)):
            child = children[index]
            child_text = " ".join(child.xpath(".//w:t/text()")).casefold()
            if marker not in child_text:
                continue
            if child.tag == qn("w:p"):
                Paragraph(child, document).paragraph_format.page_break_before = True
            else:
                break_paragraph = OxmlElement("w:p")
                child.addprevious(break_paragraph)
                Paragraph(break_paragraph, document).paragraph_format.page_break_before = True
            search_from = index + 1
            break


def _append_source_images(
    document: Document, source_pdf: Path, page_indices: list[int]
) -> None:
    images = []
    with fitz.open(source_pdf) as pdf:
        for page_index in page_indices:
            page = pdf[page_index]
            page_number = page_index + 1
            for image_info in page.get_images(full=True):
                image = pdf.extract_image(image_info[0])
                if image and image.get("image"):
                    images.append((page_number, image["image"]))
    if not images:
        return

    document.add_page_break()
    document.add_heading("Images extracted from the PDF", level=1)
    for page_number, image_bytes in images:
        document.add_paragraph(f"Image from PDF page {page_number}")
        document.add_picture(BytesIO(image_bytes), width=Inches(5.5))
