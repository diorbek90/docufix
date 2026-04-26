from django.contrib import admin
from .models import PDFDocument, WordDocument


@admin.register(PDFDocument)
class PDFDocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "file", "short_text")

    def short_text(self, obj):
        return obj.text[:50] if obj.text else ""


@admin.register(WordDocument)
class WordDocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "file", "short_text")

    def short_text(self, obj):
        return obj.text[:50] if obj.text else ""