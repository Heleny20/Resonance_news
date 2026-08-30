# Еженедельный новостной дайджест

# Описание
Данный проект представляет собой автоматизированный скрипт на языке Python, предназначенный для регулярного формирования и отправки новостного дайджеста в Telegram-канал или чат. Скрипт получает свежие мировые новости через RSS-ленту Google News, анализирует их с помощью нейросети Google Gemini API и формирует сводку из пяти наиболее важных мировых событий с неопределенным исходом на ближайшие две недели.

# Основные возможности
Сбор актуальных заголовков мировых новостей через RSS.
Фильтрация и анализ событий с помощью языковой модели Gemini 3.6 Flash.
Определение даты публикации и прогнозирование возможных исходов событий с оценкой вероятностей.
Автоматическая отправка структурированного сообщения в Telegram.
Обработка сетевых ошибок и повторные попытки при превышении лимитов запросов.

# Переменные окружения
Для работы скрипта необходимо настроить следующие секреты в GitHub Secrets:
GEMINI_API_KEY: Ключ доступа к Google Gemini API.
TELEGRAM_BOT_TOKEN: Токен Telegram-бота.
TELEGRAM_CHAT_ID: Идентификатор целевого чата или канала.

# Запуск
Скрипт автоматически запускается по расписанию с помощью GitHub Actions, а также может быть запущен вручную во вкладке Actions.

==================================================

Weekly News Digest Bot

Description
This project is an automated Python script designed to regularly generate and send a weekly news digest to a Telegram channel or chat. The script retrieves fresh world news via the Google News RSS feed, analyzes them using the Google Gemini API, and creates a summary of five major world events with uncertain outcomes expected in the next two weeks.

Key Features

Aggregation of current world news headlines via RSS.

Event filtering and analysis using the Gemini 3.6 Flash model.

Extraction of publication dates and forecasting of possible outcomes with probability assessments.

Automated structured message delivery to Telegram.

Built-in error handling and retry logic for network or rate limit issues.

Environment Variables
The following secrets must be configured in GitHub Secrets:

GEMINI_API_KEY: Access key for the Google Gemini API.

TELEGRAM_BOT_TOKEN: Telegram bot API token.

TELEGRAM_CHAT_ID: Target chat or channel ID.

Execution
The script runs automatically on a schedule via GitHub Actions and can also be triggered manually from the Actions tab.
