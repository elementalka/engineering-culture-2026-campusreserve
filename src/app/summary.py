"""Операційне зведення заявок для внутрішнього читача."""

from secrets import compare_digest

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import PlainTextResponse
from jinja2 import Template

from app.config import settings
from app.storage import storage

router = APIRouter()
template = Template(
    "Записів: {{ items|length }}\n{% for item in items %}- {{ item.title }}\n{% endfor %}"
)


@router.get("/summary", response_class=PlainTextResponse)
def summary(x_internal_key: str = Header(default="")) -> str:
    expected = settings.internal_api_key
    if not expected:
        raise HTTPException(status_code=503, detail="Внутрішнє зведення не налаштовано")
    if not compare_digest(x_internal_key.encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Потрібен дійсний ключ")
    return template.render(items=storage.list_all())
