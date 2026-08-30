import os
import requests

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_tg(text):
    for chunk in [text[i:i+4000] for i in range(0, len(text), 4000)]:
        requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={"chat_id": CHAT_ID, "text": chunk}
        )

prompt = (
    "Найди 5 актуальных мировых новостей за последнюю неделю с неопределенным исходом "
    "(выборы, геополитика, космос, забастовки в Израиле и мире), результаты которых станут известны в течение 1-4 недель.\n"
    "Формат для каждого события:\n"
    "1. Событие и сроки\n"
    "2. Возможные исходы (Сценарий А / Б)\n"
    "3. Вероятности в % и краткий анализ\n"
    "4. Идея вопроса для МАК/карт\n\n"
    "Не используй Markdown-символы вроде звездочек и решеток."
)

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
payload = {
    "contents": [{"parts": [{"text": prompt}]}],
    "tools": [{"google_search": {}}]
}

try:
    response = requests.post(url, json=payload).json()
    
    # Проверка на ошибку API (например, неверный ключ)
    if "error" in response:
        err_msg = f"Ошибка Gemini API: {response['error'].get('message', 'Неизвестный сбой')}"
        print(err_msg)
        send_tg(err_msg)
    elif "candidates" in response and response["candidates"]:
        text = response["candidates"][0]["content"]["parts"][0]["text"]
        send_tg(text)
        print("Дайджест успешно отправлен!")
    else:
        msg = f"Ответ от API не содержит новостей: {response}"
        print(msg)
        send_tg(msg)

except Exception as e:
    err = f"Системная ошибка: {e}"
    print(err)
    send_tg(err)
