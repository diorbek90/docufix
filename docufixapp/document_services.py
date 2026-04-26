import tempfile
from pathlib import Path

from docx import Document as DocxDocument
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from django.conf import settings


font_path = Path(settings.BASE_DIR) / "DejaVuSans.ttf"
pdfmetrics.registerFont(TTFont("DejaVuSans", str(font_path)))


def create_docx_from_text(text: str):
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
    temp_path = temp_file.name
    temp_file.close()

    doc = DocxDocument()

    for line in text.split("\n"):
        doc.add_paragraph(line)

    doc.save(temp_path)
    return temp_path


def create_pdf_from_text(text: str):
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    temp_path = temp_file.name
    temp_file.close()

    c = canvas.Canvas(temp_path)
    c.setFont("DejaVuSans", 12)

    x = 50
    y = 800
    line_height = 20
    max_chars = 90

    lines = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            lines.append("")
            continue

        while len(paragraph) > max_chars:
            lines.append(paragraph[:max_chars])
            paragraph = paragraph[max_chars:]
        lines.append(paragraph)

    for line in lines:
        if y < 50:
            c.showPage()
            c.setFont("DejaVuSans", 12)
            y = 800

        c.drawString(x, y, line)
        y -= line_height

    c.save()
    return temp_path