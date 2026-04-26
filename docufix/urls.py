from django.contrib import admin
from django.urls import path
from django.conf.urls.static import static
from django.conf import settings

from docufixapp.views import PDFUploadAPIView, WordUploadAPIView, TextAPIView
from userapp.views import RegisterAPIView, LoginAPIView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/pdf/", PDFUploadAPIView.as_view(), name="pdf_upload"),
    path("api/word/", WordUploadAPIView.as_view(), name="word_upload"),
    path("api/text/", TextAPIView.as_view(), name="text_upload"),
    path("register/", RegisterAPIView.as_view(), name="register"),
    path("login/", LoginAPIView.as_view(), name="login"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)