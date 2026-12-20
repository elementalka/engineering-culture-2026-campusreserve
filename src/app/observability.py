"""Структуровані журнали і метрики одного процесу."""

import json
import logging
from collections import Counter, deque
from datetime import UTC, datetime
from math import ceil
from threading import Lock
from time import perf_counter
from uuid import uuid4

from fastapi import Request

logger = logging.getLogger("campusreserve")
if not logger.handlers:
    logger.addHandler(logging.StreamHandler())
logger.setLevel(logging.INFO)
logger.propagate = False

lock = Lock()
codes: Counter[int] = Counter()
durations: deque[float] = deque(maxlen=10000)


def event(name: str, level: int = logging.INFO, **fields) -> None:
    row = {
        "ts": datetime.now(UTC).isoformat(),
        "level": logging.getLevelName(level).lower(),
        "event": name,
        **fields,
    }
    logger.log(level, json.dumps(row, ensure_ascii=False))


def metrics() -> dict:
    with lock:
        times = sorted(durations)
        return {
            "requests_total": sum(codes.values()),
            "errors_total": sum(count for code, count in codes.items() if code >= 500),
            "status_codes": dict(codes),
            "duration_ms_p95": round(times[ceil(len(times) * 0.95) - 1], 2) if times else 0,
        }


async def record_request(request: Request, call_next):
    request_id = uuid4().hex
    request.state.request_id = request_id
    started = perf_counter()
    status = 500
    fields = {"request_id": request_id, "method": request.method, "path": request.url.path[:256]}
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception as error:
        fields["error"] = type(error).__name__
        raise
    finally:
        duration = (perf_counter() - started) * 1000
        with lock:
            codes[status] += 1
            durations.append(duration)
        level = (
            logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO
        )
        event("request", level, **fields, status=status, duration_ms=round(duration, 2))
