from django.db import models
import PyPDF2
from docx import Document as DocxDocument


class PDFDocument(models.Model):
    file = models.FileField(upload_to='pdfs/')
    text = models.TextField(blank=True, null=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        text = ""

        if self.file:
            try:
                with open(self.file.path, "rb") as f:
                    reader = PyPDF2.PdfReader(f)

                    for page in reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
            except Exception as e:
                print("Ошибка при чтении PDF:", e)

        self.text = text.strip()
        super().save(update_fields=["text"])


class WordDocument(models.Model):
    file = models.FileField(upload_to='words/')
    text = models.TextField(blank=True, null=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        text = ""

        if self.file:
            try:
                doc = DocxDocument(self.file.path)
                for paragraph in doc.paragraphs:
                    if paragraph.text:
                        text += paragraph.text + "\n"
            except Exception as e:
                print("Ошибка при чтении Word:", e)

        self.text = text.strip()
        super().save(update_fields=["text"])