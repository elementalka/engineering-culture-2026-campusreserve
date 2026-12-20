# CampusReserve

[![CI](https://github.com/elementalka/engineering-culture-2026-campusreserve/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/elementalka/engineering-culture-2026-campusreserve/actions/workflows/ci.yml)

## Призначення

CampusReserve — навчальний API для обліку заявок на бронювання аудиторій. Диспетчер створює запис із назвою, описом і статусом, переглядає список та відкриває окрему заявку за її ID. Для перевірок використовуйте вигадані назви й описи. Записи зберігаються в пам’яті одного процесу й очищаються при перезапуску.

## Вимоги

- Python 3.12 або новіший.
- GNU Make і POSIX shell для команд нижче. На Windows підійде Codespaces або WSL.
- Доступ до PyPI під час першого встановлення залежностей.

## Запуск

```bash
git clone https://github.com/elementalka/engineering-culture-2026-campusreserve.git
cd engineering-culture-2026-campusreserve
APP_ENV=local make run
```

`make run` створює віртуальне оточення і запускає сервіс на порту 8000. У другому терміналі:

```bash
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/items
```

`/health` повертає JSON зі статусом `ok` і версією. Для інтерактивних запитів відкрийте [Swagger UI](http://127.0.0.1:8000/docs). Для створення заявки використайте `POST /items`, наприклад із тілом `{"title":"Семінар групи A","description":"Навчальний приклад","status":"new"}`. Доступні статуси `new`, `in_progress` і `done`. Вони описують обробку заявки. Сервіс веде облік заявок, перевірка зайнятості приміщень до цієї версії не входить.

У списку можна одночасно застосувати фільтр і сортування:

```bash
curl -fsS 'http://127.0.0.1:8000/items?status=done&sort=-created_at'
```

Без `status` повертаються всі заявки. `created_at` упорядковує від найстаріших до найновіших і є стандартним значенням. `-created_at` упорядковує навпаки. Невідомий статус або напрям сортування дає 422.

Щоб змінити тільки статус заявки, підставте ID із відповіді `POST /items`:

```bash
curl -fsS -X PATCH http://127.0.0.1:8000/items/1 \
  -H 'Content-Type: application/json' \
  -d '{"status":"done"}'
```

`PATCH /items/{id}` приймає `title`, `description` та `status`. Повертає 200 з оновленою заявкою і 404 для відсутнього ID. Пропущені поля зберігаються. Порожній об’єкт повертає поточний запис. Неприпустимі значення й сторонні поля дають 422.

Щоб прибрати помилкову заявку, підставте її ID:

```bash
curl -isS -X DELETE http://127.0.0.1:8000/items/1
```

Успішний DELETE повертає 204 без тіла. Повторний DELETE і GET видаленої заявки повертають 404.

## Запуск з релізу

Для Docker використовуйте стабільний тег:

```bash
docker run --rm -p 8000:8000 ghcr.io/elementalka/engineering-culture-2026-campusreserve:v0.1.0
```

Перевірте `curl -fsS http://127.0.0.1:8000/health`. Відповідь містить статус `ok` і версію.

CSV для звіту доступний через `GET /items/export?status=done` і
`GET /reports/export.csv?status=done`. Невказаний статус означає всі записи.

## Тести

```bash
make test
make lint
```

## Конфігурація

Для локальних налаштувань скопіюйте `cp .env.example .env` і заповніть лише потрібні ключі. Порожній ключ використовує стандартне значення, якщо воно задане. Для `APP_ENV` вкажіть непорожнє значення, наприклад `local`. Файл `.env` ігнорується Git.

| Ключ | Для чого | Стандартне значення |
| --- | --- | --- |
| `APP_NAME` | Назва в OpenAPI та журналі запуску | Starter Service |
| `APP_ENV` | Обов’язкова позначка середовища, наприклад `local` або `production` | Відсутнє |
| `APP_HOST` | Адреса прослуховування | 127.0.0.1 |
| `APP_PORT` | HTTP-порт | 8000 |
| `APP_LOG_LEVEL` | Рівень логів Uvicorn | info |
| `APP_RELOAD` | Перезапуск після зміни коду | 0. Команда `make run` встановлює 1 |

[Робоча угода](CONTRIBUTING.md) описує перевірки перед злиттям.

## Документація

- [Документи в репозиторії](docs/)
- [Сайт документації](https://elementalka.github.io/engineering-culture-2026-campusreserve/)
- [Runbook](docs/runbook.md)
