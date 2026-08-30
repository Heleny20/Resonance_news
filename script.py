import os
import requests
from google import genai
from google.genai import types

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")

def send_tg(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    for chunk in [str(text)[i:i+3900] for i in range(0, len(str(text)), 3900)]:
        requests.post(url, json={"chat_id": CHAT_ID, "text": chunk})

try:
    if not GEMINI_KEY:
        send_tg("⚠️ Ошибка: Секрет GEMINI_API_KEY не найден в настройках GitHub Secrets.")
    else:
        client = genai.Client(api_key=GEMINI_KEY)
        
        prompt = (
            "Найди 5 актуальных мировых новостей за последнюю неделю с неопределенным исходом "
            "(выборы, геополитика, космос, забастовки в Израиле и мире), результаты которых станут известны в течение 1-4 недель.\n"
            "Формат для каждого события:\n"
            "1. Событие и сроки\n"
            "2. Возможные исходы (Сценарий А / Б)\n"
            "3. Вероятности в % и краткий анализ\n"
            "4. Идея вопроса для МАК/карт\n\n"
            "Пиши простым текстом без Markdown-символов (*, #, _)."
        )

        response = client.models.generate_content(
            model='gemini-2.0-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            )
        )
        send_tg(response.text)

except Exception as e:
    send_tg(f"⚠️ Ошибка выполнения: {type(e).__name__} — {e}")
