import os
import json
import urllib.request
import xml.etree.ElementTree as ET
import time
import email.utils

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    for chunk in [text[i:i+3900] for i in range(0, len(text), 3900)]:
        data = json.dumps({"chat_id": CHAT_ID, "text": chunk}).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(req, timeout=15)
        except Exception as err:
            print("Telegram Error:", err)

# Извлечение мировых новостей за ПОСЛЕДНИЕ 7 ДНЕЙ из Google News RSS
def get_fresh_news():
    rss_url = "https://news.google.com/rss/search?q=when:7d&hl=ru&gl=RU&ceid=RU:ru"
    for attempt in range(2):
        try:
            req = urllib.request.Request(
                rss_url, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                tree = ET.fromstring(resp.read())
                items = tree.findall('.//item')[:30]
                headlines = []
                for item in items:
                    title = item.find('title').text if item.find('title') is not None else ""
                    pub_date = item.find('pubDate').text if item.find('pubDate') is not None else ""
                    
                    date_str = ""
                    if pub_date:
                        try:
                            dt = email.utils.parsedate_to_datetime(pub_date)
                            date_str = dt.strftime("%d.%m.%Y")
                        except Exception:
                            date_str = ""
                    
                    headlines.append(f"- [Дата: {date_str}] {title}")
                return "\n".join(headlines)
        except Exception as e:
            print(f"RSS Attempt {attempt + 1} Warning:", e)
            time.sleep(2)
    return ""

if not GEMINI_KEY or not BOT_TOKEN or not CHAT_ID:
    send_telegram("⚠️ Не найдены секретные ключи в GitHub Secrets!")
    exit(1)

fresh_headlines = get_fresh_news()

prompt = f"""Вот список новостей, опубликованных за прошедшую неделю:
{fresh_headlines}

Проанализируй весь список и выбери 5 самых главных мировых событий прошедшей недели с неопределенным исходом, результаты которых станут известны в ближайшие 2 недели.
Темы: геополитика, космос, выборы, технологии и культура. Делай упор на событиях в Ближнем Востоке, США, странах ЕС, Украине.
Исключи новости про катастрофы, криминал, спорт и локальные происшествия. 

ТРЕБОВАНИЯ К ФОРМАТУ:
1. Текст должен быть сжатым и вмещаться в одно сообщение Telegram.
2. Не используй Markdown-символы (*, #, _).
3. Обязательно указывай дату публикации новости и ожидаемый срок исхода.

Структура для каждого из 5 событий:
📌 Событие: (название и суть)
📅 Дата новости: (дата публикации новости из предоставленного списка в формате ДД.ММ.ГГГГ)
🗓 Срок исхода: (конкретная дата или период наступления результатов)
🔮 Исходы: Вариант А / Вариант Б
📊 Вероятность: % vs % (одна фраза короткого анализа)
"""

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.6-flash:generateContent?key={GEMINI_KEY}"
payload = {"contents": [{"parts": [{"text": prompt}]}]}

max_retries = 3
for attempt in range(max_retries):
    try:
        req_data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=req_data, headers={"Content-Type": "application/json"})
        
        # Увеличен таймаут до 60 секунд для ответа от Gemini
        with urllib.request.urlopen(req, timeout=60) as response:
            res_body = json.loads(response.read().decode("utf-8"))
            
            if "candidates" in res_body and len(res_body["candidates"]) > 0:
                parts = res_body["candidates"][0].get("content", {}).get("parts", [])
                text = "".join([p.get("text", "") for p in parts if "text" in p])
                send_telegram(f"🔮 ЕЖЕНЕДЕЛЬНЫЙ ДАЙДЖЕСТ СОБЫТИЙ:\n\n{text}")
                break
            else:
                send_telegram(f"⚠️ Ошибка ответа API: {res_body}")
                break

    except urllib.error.HTTPError as e:
        if e.code in (503, 429) and attempt < max_retries - 1:
            time.sleep(5 * (attempt + 1))
            continue
        err_text = e.read().decode('utf-8')
        send_telegram(f"⚠️ Ошибка HTTP {e.code}:\n{err_text}")
        break
    except Exception as e:
        if attempt < max_retries - 1:
            time.sleep(5)
            continue
        send_telegram(f"⚠️ Ошибка скрипта: {e}")
        break
