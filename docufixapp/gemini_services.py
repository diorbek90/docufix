import time
from google import genai
from django.conf import settings


def get_gemini_client():
    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY не найден в settings.py")
    return genai.Client(api_key=settings.GEMINI_API_KEY)


def correct_text_with_gemini(text: str) -> str:
    client = get_gemini_client()

    prompt = f"""
Исправь орфографические, пунктуационные и грамматические ошибки в тексте.
Сохрани смысл.
Не добавляй комментарии.
Верни только исправленный текст.

Текст:
{text}
""".strip()

    last_error = None

    for _ in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            return response.text.strip() if response.text else ""
        except Exception as e:
            last_error = e
            time.sleep(2)

    raise last_error