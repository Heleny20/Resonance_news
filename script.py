import os
import requests

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

prompt = (
    "Найди 5 актуальных мировых новостей за последнюю неделю с неопределенным исходом "
    "(выборы, геополитика, космос, забастовки в Израиле и мире), результаты которых станут известны в течение 1-4 недель.\n"
    "Формат для каждого события:\n"
    "1. Событие и сроки\n"
    "2. Возможные исходы (Сценарий А / Б)\n"
    "3. Вероятности в % и краткий анализ\n"
    "4. Идея вопроса для МАК/карт\n\n"
    "Не используй сложную разметку."
)

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
payload = {
    "contents": [{"parts": [{"text": prompt}]}],
    "tools": [{"google_search": {}}]
}

try:
    response = requests.post(url, json=payload)
    response.raise_for_status()
    data = response.json()
    
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    print("Успешно получен ответ от Gemini!")
    
    # Отправка в Telegram
    for chunk in [text[i:i+4000] for i in range(0, len(text), 4000)]:
        tg_res = requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={"chat_id": CHAT_ID, "text": chunk}
        )
        print("Статус Telegram:", tg_res.status_code, tg_res.text)
        tg_res.raise_for_status()

except Exception as e:
    print(f"Ошибка: {e}")
    raise e
