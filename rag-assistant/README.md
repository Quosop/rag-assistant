# ИИ-ассистент для студентов (RAG + Telegram)

Бесплатный стек: **GigaChat API (Freemium)** + **ChromaDB** + локальные эмбеддинги
`multilingual-e5` + **aiogram 3** (long polling).

## Структура
```
bot/      Telegram-бот, история и оценки 👍/👎 (SQLite)
rag/      поиск, промпт, вызов LLM, консольный режим
ingest/   загрузка, чанкинг и индексация документов
eval/     тестовые вопросы и прогон для оценки качества
data/     исходные документы (PDF, DOCX, MD, TXT, HTML)
db/       векторная база (создаётся индексацией)
```

## Быстрый старт
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # впишите GIGACHAT_CREDENTIALS и TELEGRAM_BOT_TOKEN

# 1. положите документы в data/ и проиндексируйте
python -m ingest.build_index --reset

# 2. минимальный уровень: запрос -> поиск -> ответ
python -m rag.cli "Какие этапы у Scrum?"

# 3. базовый/оптимальный: Telegram-бот
python -m bot.main
```

## Где взять ключи
- **GigaChat:** developers.sber.ru → вход через СберID → создать проект GigaChat API → «Ключ авторизации».
  Scope для физлица: `GIGACHAT_API_PERS`.
- **Telegram:** @BotFather → `/newbot` → токен.

## Оценка качества (критерий: 20+ вопросов)
```bash
python -m eval.run_eval
```
Откройте `eval/results.csv` в Excel, проставьте 1/0 в колонке «релевантно» и посчитайте долю.
Список вопросов — `eval/questions.txt` (добавьте свои, последний вопрос проверяет отказ вне базы).

## Что подкручивать, если ответы плохие
| Симптом | Что менять (`.env`) |
|---|---|
| Ответ неполный, не хватает контекста | `TOP_K` 5 → 7–8 |
| Ассистент отвечает по нерелевантным кускам | `MIN_SCORE` (начните с 0.75 для e5, смотрите на score) |
| Чанки режутся посреди мысли | `CHUNK_MAX_CHARS`, `CHUNK_OVERLAP`, структура исходников |
| Слабый русский поиск | `EMBED_MODEL=BAAI/bge-m3` (тяжелее) |
| Мало памяти на сервере | `EMBED_MODEL=intfloat/multilingual-e5-small` |
После смены модели эмбеддингов базу нужно пересобрать: `--reset`.

## Деплой (Docker, на ноутбуке или VPS)
```bash
python -m ingest.build_index --reset   # база собирается локально
docker compose up -d --build
docker compose logs -f
```
Папка `db/` монтируется в контейнер. Модель эмбеддингов скачивается при первом запуске
(нужен интернет) и кэшируется в томе `hf_cache`.

## Известные ограничения
- GigaChat Freemium: один поток генерации, запросы обрабатываются по очереди.
- Поиск идёт по текущему вопросу; история диалога передаётся только в LLM.
- PDF-сканы без текстового слоя не индексируются (нужен OCR).
- `GIGACHAT_VERIFY_SSL=false` удобно для учебного проекта; для чистоты установите сертификат Минцифры.
