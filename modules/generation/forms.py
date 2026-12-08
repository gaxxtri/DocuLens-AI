from pathlib import Path
from reportlab.pdfgen import canvas


def generate_form(output_path: str | Path, fields: list[dict]) -> Path:
    output = Path(output_path)
    pdf = canvas.Canvas(str(output))
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(72, 750, "Document Form")
    y = 710
    for index, field in enumerate(fields):
        name = str(field.get("name") or f"field_{index + 1}")
        pdf.setFont("Helvetica", 10)
        pdf.drawString(72, y, str(field.get("label", "")))
        pdf.acroForm.textfield(
            name=name,
            tooltip=str(field.get("label", name)),
            x=72,
            y=y - 24,
            width=300,
            height=20,
            borderStyle="solid",
            borderWidth=1,
        )
        y -= 50
    pdf.save()
    return output
