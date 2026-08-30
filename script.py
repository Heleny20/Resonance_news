import os
import json
import urllib.request

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    for chunk in [text[i:i+3000] for i in range(0, len(text), 3000)]:
        data = json.dumps({"chat_id": CHAT_ID, "text": chunk}).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(req)
        except Exception as err:
            print("Telegram Error:", err)

if not GEMINI_KEY or not BOT_TOKEN or not CHAT_ID:
    send_telegram("⚠️ Не найдены секретные ключи в GitHub Secrets!")
    exit(1)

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

# Вызов актуальной модели Gemini 3.6 Flash
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.6-flash:generateContent?key={GEMINI_KEY}"
payload = {"contents": [{"parts": [{"text": prompt}]}]}

try:
    req_data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=req_data, headers={"Content-Type": "application/json"})
    
    with urllib.request.urlopen(req) as response:
        res_body = json.loads(response.read().decode("utf-8"))
        
        if "candidates" in res_body and len(res_body["candidates"]) > 0:
            parts = res_body["candidates"][0].get("content", {}).get("parts", [])
            text = "".join([p.get("text", "") for p in parts if "text" in p])
            send_telegram(f"🔮 ЕЖЕНЕДЕЛЬНЫЙ ДАЙДЖЕСТ ДЛЯ МАК:\n\n{text}")
        else:
            send_telegram(f"⚠️ Ответ от API без результатов: {res_body}")

except urllib.error.HTTPError as e:
    err_text = e.read().decode('utf-8')
    send_telegram(f"⚠️ Ошибка HTTP {e.code}:\n{err_text}")
except Exception as e:
    send_telegram(f"⚠️ Ошибка скрипта: {e}")
