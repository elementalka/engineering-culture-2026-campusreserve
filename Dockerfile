FROM python:3.12-slim

WORKDIR /app
LABEL org.opencontainers.image.source="https://github.com/elementalka/engineering-culture-2026-campusreserve"

# Конфігурація контейнера надходить через оточення. Python читає код з src.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Зміна коду не скидає кеш встановлення залежностей.
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Сервіс потребує лише читання файлів застосунку.
RUN useradd --create-home --uid 1000 app
USER app

# Точка входу спільна з make run. Порт і хост читаються з оточення.
EXPOSE 8000
CMD ["python", "-m", "app"]
