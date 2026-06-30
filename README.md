# Docs Agent

FastAPI-сервис для автоматической обработки заказ-нарядов авторемонта.

## Что делает

1. Принимает XLSX-документ (загрузка или ссылка на Google Sheets)
2. Парсит позиции: тип (`Деталь` / `Работа`), название, количество
3. Сопоставляет каждую позицию со справочником номенклатуры (`core/docs/nomenclature.xlsx`) через LLM
4. Отправляет результат в CRM через API

## Эндпоинты

| Метод | Эндпоинт | Описание |
|---|---|---|
| POST | `/normalize_doc/url` | Парсинг Google Sheets → `[{kind, name, count}]` |
| POST | `/normalize_doc/doc` | Парсинг XLSX-файла → `[{kind, name, count}]` |
| POST | `/get_nomenclature/url` | Парсинг + сопоставление с номенклатурой |
| POST | `/get_nomenclature/doc` | То же, загрузка файлом |
| POST | `/pipeline/url` | Полный цикл: парсинг → номенклатура → CRM |
| POST | `/pipeline/doc` | То же, загрузка файлом |

Все эндпоинты принимают query-параметр `model` (по умолчанию `openai|gpt-5.4-mini`).

`/pipeline/*` возвращает:
```json
{
  "created": [...],
  "needs_review": [...]
}
```
Позиции с `confidence < 0.7` попадают в `needs_review` и не отправляются в CRM.

## Стек

- **FastAPI** — веб-сервер
- **LangChain + OpenAI** — парсинг и сопоставление номенклатуры
- **pandas + rapidfuzz** — локальный парсинг длокумента без LLM (быстрый путь)
- **httpx** — загрузка Google Sheets и запросы в CRM

## Запуск

```bash
pip install -r requirements.txt
cp .env.example .env  # заполнить токены
python main.py
```

### Переменные окружения

```
OPENAI_API_TOKEN=
CRM_USERNAME=
CRM_PASSWORD=
CRM_LOGIN_URL=
CRM_CREATE_URL=
PROXY_LIST=[]  # JSON-массив прокси для OpenAI запросов
```

## Архитектура

```
xlsx / Google Sheets URL
  ↓
local parse (pandas + rapidfuzz)   ← быстро, без LLM
  ↓ (если не распознано)
LLM parse (OpenAI structured output)
  ↓
LLM nomenclature matching          ← сопоставление со справочником
  ↓
CRM API (Bearer-токен)
```
