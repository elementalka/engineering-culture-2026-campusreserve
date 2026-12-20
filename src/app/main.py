"""HTTP-ендпойнти для перевірки сервісу й роботи із заявками."""

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.observability import event, metrics, record_request
from app.reports import export_csv
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)
app.include_router(summary_router)
app.include_router(reports_router)
app.get("/items/export")(export_csv)

app.middleware("http")(record_request)
app.get("/metrics")(metrics)


@app.exception_handler(Exception)
async def internal_error(request: Request, error: Exception) -> JSONResponse:
    return JSONResponse(
        {"detail": "Внутрішня помилка сервісу"},
        status_code=500,
        headers={"X-Request-ID": request.state.request_id},
    )


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/items", response_model=list[Item])
def list_items(status: ItemStatus | None = None, sort: str = "created_at") -> list[Item]:
    if sort not in ("created_at", "-created_at"):
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")

    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    return sorted(items, key=lambda item: item.created_at, reverse=sort == "-created_at")


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    event("item.created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    updated = storage.update(item_id, payload)
    if updated is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return updated


@app.delete("/items/{item_id}", status_code=204, response_class=Response)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return Response(status_code=204)
