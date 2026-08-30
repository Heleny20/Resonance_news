import os
import requests

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

prompt = (
    "Найди 5 актуальных мировых новостей за последнюю неделю с неопределенным исходом "
    "(выборы, геополитика, космос, забастовки в Израиле и мире), результаты которых станут известны в течение 1-4 недель.\n"
    "Формат для каждого события:\n"
    "1. 📌 **Событие и сроки**\n"
    "2. 🔮 **Возможные исходы (Сценарий А / Б)**\n"
    "3. 📊 **Вероятности в % и краткий анализ**\n"
    "4. 🃏 **Идея вопроса для МАК/карт**"
)

# Запрос к Gemini API с включенным веб-поиском
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
payload = {
    "contents": [{"parts": [{"text": prompt}]}],
    "tools": [{"google_search": {}}]
}

try:
    response = requests.post(url, json=payload).json()
    text = response["candidates"][0]["content"]["parts"][0]["text"]
    
    # Отправка в Telegram (разбиваем, если сообщение длинное)
    for chunk in [text[i:i+4000] for i in range(0, len(text), 4000)]:
        requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={"chat_id": CHAT_ID, "text": chunk, "parse_mode": "Markdown"}
        )
except Exception as e:
    requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={"chat_id": CHAT_ID, "text": f"Ошибка генерации дайджеста: {e}"}
    )
