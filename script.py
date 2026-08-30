import os
import json
import urllib.request
import xml.etree.ElementTree as ET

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

# 1. Сбор реальных свежих новостей из бесплатного RSS Google News
def get_fresh_news():
    rss_url = "https://news.google.com/rss?hl=ru&gl=RU&ceid=RU:ru"
    try:
        req = urllib.request.Request(rss_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as resp:
            tree = ET.fromstring(resp.read())
            items = tree.findall('.//item')[:8]
            headlines = [f"- {item.find('title').text}" for item in items if item.find('title') is not None]
            return "\n".join(headlines)
    except Exception as e:
        print("RSS Error:", e)
        return ""

if not GEMINI_KEY or not BOT_TOKEN or not CHAT_ID:
    send_telegram("⚠️ Не найдены секретные ключи в GitHub Secrets!")
    exit(1)

fresh_headlines = get_fresh_news()

prompt = f"""Ниже приведены реальные заголовки свежих новостей:
{fresh_headlines}

Выбери из них 5 самых значимых событий с неопределенным исходом. 
Составь дайджест для метафорических карт (МАК).

ТРЕБОВАНИЯ К ФОРМАТУ И ЛОГИКЕ:
1. Текст должен быть сжатым и вмещаться в одно сообщение Telegram.
2. Не используй Markdown-символы (*, #, _).
3. Вопрос для МАК должен быть СТРОГО СВЯЗАН с главной метафорой новости!
   - Если новость про переговоры/конфликт — вопрос про внутренний компромисс и уступки.
   - Если про границы/санкции/забастовки — вопрос про отстаивание личных границ.
   - Если про выборы/реформы — вопрос про выбор пути или внутреннее голосование за себя.
   - Если про запуски/технологии — вопрос про риск, прорыв или преодоление старого притяжения.

Структура для каждого из 5 событий:
📌 Событие: (название и суть)
🔮 Исходы: Вариант А / Вариант Б
📊 Вероятность: % vs % (короткая причина)
🃏 Вопрос для МАК: (глубокий вопрос, вытекающий из метафоры этой новости)
"""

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
            send_telegram(f"⚠️ Ошибка ответа API: {res_body}")

except Exception as e:
    send_telegram(f"⚠️ Ошибка выполнения: {e}")
