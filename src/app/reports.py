"""JSON-зведення і CSV, сформований у пам’яті."""

import csv
import io
from collections import Counter
from typing import Annotated

from fastapi import APIRouter, Query, Response
from pydantic import BaseModel, ConfigDict

from app.models import Item, ItemStatus
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "status", "created_at")


class ExportOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: ItemStatus | None = None


def build_csv(items: list[Item]) -> str:
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for item in items:
        title = item.title
        if title.lstrip().startswith(("=", "+", "-", "@")) or title.startswith(("\t", "\r", "\n")):
            title = "'" + title
        writer.writerow((item.id, title, item.status.value, item.created_at.isoformat()))
    return buffer.getvalue()


@router.get("/summary")
def summary() -> dict[str, int]:
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv(options: Annotated[ExportOptions, Query()]) -> Response:
    items = storage.list_all()
    if options.status is not None:
        items = [item for item in items if item.status == options.status]
    return Response(
        content=build_csv(items),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="items.csv"'},
    )
