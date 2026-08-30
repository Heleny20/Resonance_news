import os
import json
import urllib.request
import time

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    for chunk in [text[i:i+3900] for i in range(0, len(text), 3900)]:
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
    "Составь 5 свежих мировых новостей за последнюю неделю с неопределенным исходом, "
    "результаты которых станут известны в ближайшие 1-4 недели (выборы, геополитика, космос, забастовки в Израиле и мире).\n\n"
    "ТРЕБОВАНИЕ К ФОРМАТУ: Пиши максимально кратко, ёмко и без воды, чтобы весь текст вместился в одно сообщение Telegram.\n"
    "Не используй Markdown-символы (*, #, _).\n\n"
    "Для каждого события соблюдай следующую структуру:\n"
    "📌 Событие: (название и дата исхода)\n"
    "🔮 Исходы: Вариант А / Вариант Б\n"
    "📊 Вероятность: % vs % (одна фраза анализа)\n"
    "🃏 Вопрос для МАК: (1 короткий вопрос)\n"
)

# Используем актуальную модель gemini-3.6-flash
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.6-flash:generateContent?key={GEMINI_KEY}"
payload = {
    "contents": [{"parts": [{"text": prompt}]}]
}

max_retries = 3
retry_delay = 15

for attempt in range(max_retries):
    try:
        req_data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=req_data, headers={"Content-Type": "application/json"})
        
        with urllib.request.urlopen(req) as response:
            res_body = json.loads(response.read().decode("utf-8"))
            
            if "candidates" in res_body and len(res_body["candidates"]) > 0:
                parts = res_body["candidates"][0].get("content", {}).get("parts", [])
                text = "".join([p.get("text", "") for p in parts if "text" in p])
                send_telegram(f"🔮 ЕЖЕНЕДЕЛЬНЫЙ ДАЙДЖЕСТ ДЛЯ МАК:\n\n{text}")
                break
            else:
                send_telegram(f"⚠️ Ответ от API без результатов: {res_body}")
                break

    except urllib.error.HTTPError as e:
        if e.code == 429:
            print(f"Превышен лимит 429. Попытка {attempt + 1} из {max_retries}. Ожидание {retry_delay} сек...")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                retry_delay *= 2
                continue
            else:
                send_telegram("⚠️ Ошибка 429: Превышен лимит запросов API. Попробуйте перезапустить workflow чуть позже.")
        else:
            err_text = e.read().decode('utf-8')
            send_telegram(f"⚠️ Ошибка HTTP {e.code}:\n{err_text}")
            break
    except Exception as e:
        send_telegram(f"⚠️ Ошибка скрипта: {e}")
        break
