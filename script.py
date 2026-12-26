import os
import json
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
import time
import email.utils
from datetime import datetime, timezone

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

MODELS = [
    "gemini-3.6-flash",       # основная
    "gemini-3.5-flash-lite",  # запасная 1 (быстрая, редко ловит 503)
    "gemini-3.1-flash-lite",  # запасная 2
    "gemini-3.8-flash",       # запасная 3
]

def send_telegram(text):
    if not text or not BOT_TOKEN or not CHAT_ID:
        print("Telegram skipped: missing token, chat_id, or text.")
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    for chunk in [text[i:i+3900] for i in range(0, len(text), 3900)]:
        data = json.dumps({"chat_id": CHAT_ID, "text": chunk}).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(req, timeout=15)
        except Exception as err:
            print("Telegram Error:", err)

def get_fresh_news():
    rss_urls = [
        "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en",
        "https://news.google.com/rss?hl=en-GB&gl=GB&ceid=GB:en",
        "https://news.google.com/rss?hl=ru&gl=UA&ceid=UA:ru",
        # или израильская лента на иврите/английском:
        "https://news.google.com/rss?hl=en-IL&gl=IL&ceid=IL:en",
        "https://www.sciencedaily.com/rss/top.xml",
        "https://phys.org/rss-feed/",
        "https://www.technologyreview.com/feed/",
        "https://www.timesofisrael.com/feed/",
        "https://news.google.com/rss/search?q=(NASA+OR+AI+OR+archaeology+OR+psychology+OR+ethics)+when:3d&hl=en-US&gl=US&ceid=US:en",
    ]
    headlines = []
    for rss_url in rss_urls:
        for attempt in range(2):
            try:
                req = urllib.request.Request(
                    rss_url,
                    headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
                )
                with urllib.request.urlopen(req, timeout=20) as resp:
                    tree = ET.fromstring(resp.read())
                    items = tree.findall('.//item')[:25]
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

                        if title:
                            headlines.append(f"- [Дата: {date_str}] {title}")
                    break
            except Exception as e:
                print(f"RSS Attempt {attempt + 1} Warning ({rss_url}):", e)
                time.sleep(2)
    return "\n".join(headlines)

if not GEMINI_KEY or not BOT_TOKEN or not CHAT_ID:
    print("⚠️ Не найдены секретные ключи в GitHub Secrets!")
    exit(1)

fresh_headlines = get_fresh_news()
if not fresh_headlines.strip():
    send_telegram("⚠️ Не удалось загрузить свежие новости из RSS.")
    exit(1)

today_str = datetime.now(timezone.utc).strftime("%d.%m.%Y")

prompt = f"""Сегодняшняя дата: {today_str}.
Вот список свежих мировых новостей за последнее время:
{fresh_headlines}

Проанализируй список и выбери 5 новостей, которые идеально подходят для исследовательской практики и постановки вопросов к метафорическим картам (МАК37).
Главный критерий отбора — в новости должна быть живая точка выбора или неопределённость, где понятны ставки, есть конфликт интересов или скрытый мотив, а исход станет известен в ближайшие 2 недели от {today_str}.
Избегай сухих протокольных сводок, катастроф, криминала и спорта. Ищи сюжеты из сфер: космос, технологии, культура, наука, общество, религия, неожиданные решения лидеров или компаний.
Ответ пиши на русском языке, даже если исходный заголовок на английском.

ТРЕБОВАНИЯ К ФОРМАТУ:
1. Не используй Markdown-символы (*, #, _).
2. Разделяй каждую из 5 новостей строкой ровно из трёх знаков равно: ===
3. Не пиши вступительного или заключительного текста — сразу начинай с первой новости.

Структура для каждого из 5 событий:
📌 Событие: (краткая суть ситуации)
📅 Дата новости: (ДД.ММ.ГГГГ из списка)
🗓 Срок исхода: (когда станет понятен результат)
⚖️ Точка выбора / развилка: (какое решение или поворот сейчас решается)
🔮 Исходы: Вариант А / Вариант Б
📊 Вероятность: % vs % (одна фраза, почему баланс именно такой)

"""

payload = {"contents": [{"parts": [{"text": prompt}]}]}
req_data = json.dumps(payload).encode("utf-8")

success = False
last_error = ""

for model in MODELS:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_KEY}"
    for attempt in range(2):
        try:
            req = urllib.request.Request(
                url,
                data=req_data,
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=60) as response:
                res_body = json.loads(response.read().decode("utf-8"))

                if "candidates" in res_body and len(res_body["candidates"]) > 0:
                    parts = res_body["candidates"][0].get("content", {}).get("parts", [])
                    text = "".join([p.get("text", "") for p in parts if "text" in p]).strip()
                    if text:
                        send_telegram(f"🔮 ДАЙДЖЕСТ ДЛЯ @Mac37_bot ({today_str})")
                        cards = [c.strip() for c in text.split("===") if c.strip()]
                        for card in cards:
                            send_telegram(card)
                            time.sleep(0.5)
                        success = True
                        break
                    else:
                        last_error = f"Модель {model} вернула пустой ответ: {res_body}"
                else:
                    last_error = f"Ошибка ответа API ({model}): {res_body}"
                    break

        except urllib.error.HTTPError as e:
            err_text = e.read().decode("utf-8", errors="replace")
            last_error = f"HTTP {e.code} ({model}):\n{err_text}"
            if e.code in (503, 429) and attempt == 0:
                time.sleep(15)
                continue
            break
        except Exception as e:
            last_error = f"Ошибка скрипта ({model}): {e}"
            if attempt == 0:
                time.sleep(10)
                continue
            break

    if success:
        break

if not success:
    send_telegram(f"⚠️ Не удалось получить дайджест ни от одной модели.\nПоследняя ошибка:\n{last_error}")
