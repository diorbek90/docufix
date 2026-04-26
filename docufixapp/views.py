from django.http import FileResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import PDFDocument, WordDocument
from .serializers import PDFDocumentSerializer, WordDocumentSerializer, TextSerializer
from .gemini_services import correct_text_with_gemini
from .document_services import create_docx_from_text, create_pdf_from_text


class PDFUploadAPIView(APIView):
    def get(self, request):
        documents = PDFDocument.objects.all()
        serializer = PDFDocumentSerializer(documents, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        uploaded_file = request.FILES.get("file")

        if not uploaded_file:
            return Response(
                {"error": "Файл не был отправлен"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not uploaded_file.name.lower().endswith(".pdf"):
            return Response(
                {"error": "Нужен PDF файл"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = PDFDocumentSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            document = serializer.save()
            original_text = document.text or ""

            if not original_text.strip():
                return Response(
                    {"error": "Не удалось извлечь текст из PDF"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            corrected_text = correct_text_with_gemini(original_text)
            output_path = create_pdf_from_text(corrected_text)

            return FileResponse(
                open(output_path, "rb"),
                as_attachment=True,
                filename="corrected_from_pdf.pdf",
                content_type="application/pdf"
            )

        except Exception as e:
            error_text = str(e)

            if "503" in error_text or "UNAVAILABLE" in error_text:
                return Response(
                    {"error": "Gemini временно перегружен. Попробуй позже."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )

            return Response(
                {"error": f"Ошибка обработки PDF: {error_text}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class WordUploadAPIView(APIView):
    def get(self, request):
        documents = WordDocument.objects.all()
        serializer = WordDocumentSerializer(documents, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        uploaded_file = request.FILES.get("file")

        if not uploaded_file:
            return Response(
                {"error": "Файл не был отправлен"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not uploaded_file.name.lower().endswith(".docx"):
            return Response(
                {"error": "Нужен DOCX файл"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = WordDocumentSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            document = serializer.save()
            original_text = document.text or ""

            if not original_text.strip():
                return Response(
                    {"error": "Не удалось извлечь текст из Word"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            corrected_text = correct_text_with_gemini(original_text)
            output_path = create_docx_from_text(corrected_text)

            return FileResponse(
                open(output_path, "rb"),
                as_attachment=True,
                filename="corrected_from_word.docx",
                content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

        except Exception as e:
            error_text = str(e)

            if "503" in error_text or "UNAVAILABLE" in error_text:
                return Response(
                    {"error": "Gemini временно перегружен. Попробуй позже."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )

            return Response(
                {"error": f"Ошибка обработки Word: {error_text}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class TextAPIView(APIView):
    def post(self, request):
        serializer = TextSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            original_text = serializer.validated_data["text"]

            if not original_text.strip():
                return Response(
                    {"error": "Текст пустой"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            corrected_text = correct_text_with_gemini(original_text)

            return Response(
                {
                    "message": "Текст обработан",
                    "original_text": original_text,
                    "corrected_text": corrected_text,
                    "original_length": len(original_text),
                    "corrected_length": len(corrected_text),
                },
                status=status.HTTP_200_OK
            )

        except Exception as e:
            error_text = str(e)

            if "503" in error_text or "UNAVAILABLE" in error_text:
                return Response(
                    {"error": "Gemini временно перегружен. Попробуй позже."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )

            return Response(
                {"error": f"Ошибка обработки текста: {error_text}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )