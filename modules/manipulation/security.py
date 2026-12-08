from pathlib import Path
from pypdf import PdfReader, PdfWriter
from pypdf.constants import UserAccessPermissions
from utils.validators import validate_pdf_file, validate_output_does_not_overwrite


def protect_pdf(pdf_path: str | Path, password: str, output_path: str | Path,
                allow_print: bool = True, allow_copy: bool = True,
                allow_modify: bool = True) -> Path:
    if not password:
        raise ValueError("A password is required")
    path = validate_pdf_file(pdf_path)
    output_path = validate_output_does_not_overwrite(output_path, [path])
    reader = PdfReader(str(path))
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    permissions = UserAccessPermissions(0)
    if allow_print:
        permissions |= UserAccessPermissions.PRINT
    if allow_copy:
        permissions |= UserAccessPermissions.EXTRACT
    if allow_modify:
        permissions |= UserAccessPermissions.MODIFY
    writer.encrypt(password, permissions_flag=permissions)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as handle:
        writer.write(handle)
    return output
