# Runbook CampusReserve

## Як запустити

Для розробки у корені репозиторію:

```bash
APP_ENV=local make run
```

Для запуску стабільного релізу:

```bash
docker run -d --name campusreserve -p 127.0.0.1:8000:8000 ghcr.io/elementalka/engineering-culture-2026-campusreserve:v0.1.0
```

## Як перевірити, що сервіс живий

```bash
curl -fsS http://127.0.0.1:8000/health
```

Очікуйте `status: ok` і версію того образу, який запустили.

## Де логи

Сервіс пише JSON у стандартний потік. Для діагностики фільтруйте
`event=request`, групуйте за `status` та звіряйте `request_id` із
заголовком `X-Request-ID`. Поточні лічильники й доступність:

```bash
curl -fsS http://127.0.0.1:8000/metrics
python tools/healthcheck.py http://127.0.0.1:8000
```

Для Docker:

```bash
docker logs --tail 50 campusreserve
```

## Як відкотити реліз

Дивіться [перевірені команди відкату](rollback.md). Після заміни контейнера
переконайтеся, що `/health` показує очікувану версію.

## 500 після зміни вікна

Якщо список заявок повертає 500, звірте `errors_total` і
`request_id` у логах. Для контейнера:

```bash
curl -fsS http://127.0.0.1:8000/metrics
docker logs --since 10m campusreserve
python tools/healthcheck.py http://127.0.0.1:8000
```

За потреби використайте [відкат](rollback.md), після чого пересвідчіться,
що GET /items та /health відповідають. Причина і контрольні показники
описані в [постмортемі](postmortems/2026-12-20-archive-window.md).
