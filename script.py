import os
import requests

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_tg(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    for chunk in [text[i:i+3900] for i in range(0, len(text), 3900)]:
        requests.post(url, json={"chat_id": CHAT_ID, "text": chunk})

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

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
payload = {
    "contents": [{"parts": [{"text": prompt}]}],
    "tools": [{"googleSearch": {}}]
}

try:
    res = requests.post(url, json=payload)
    data = res.json()
    
    if "error" in data:
        send_tg(f"⚠️ Ошибка Gemini API:\n{data['error'].get('message')}")
    elif "candidates" in data and len(data["candidates"]) > 0:
        candidate = data["candidates"][0]
        if "content" in candidate and "parts" in candidate["content"]:
            parts = candidate["content"]["parts"]
            text = "".join([p.get("text", "") for p in parts if "text" in p])
            send_tg(text if text else "API вернул пустой ответ.")
        else:
            send_tg(f"⚠️ Ответ заблокирован фильтром: {candidate.get('finishReason')}")
    else:
        send_tg(f"⚠️ Ошибка ответа API:\n{str(data)[:500]}")

except Exception as e:
    send_tg(f"⚠️ Ошибка скрипта: {e}")
