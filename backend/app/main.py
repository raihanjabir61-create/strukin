"""Entry point aplikasi FastAPI StrukIn."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.business_logic.interfaces.log_tracker import LogEntry
from app.business_logic.services.audit_service import shared_memory_tracker
from app.config import settings
from app.database.seed import seed_default_categories
from app.database.session import SessionLocal
from app.presentation.exception_handlers import register_exception_handlers
from app.presentation.routes import (
    audit_routes,
    auth_routes,
    category_routes,
    dashboard_routes,
    receipt_routes,
    transaction_routes,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Seed kategori bawaan saat startup jika tabel sudah tersedia
    try:
        with SessionLocal() as db:
            seed_default_categories(db)
    except Exception:
        pass
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API Pencatatan & Monitoring Pengeluaran Berbasis OCR dan AI (StrukIn)",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)


@app.middleware("http")
async def record_request_in_memory_tracker(request, call_next):
    """Mencatat setiap request HTTP ke MemoryLogTracker (Materi 1)."""
    response = await call_next(request)
    ip = request.client.host if request.client else "127.0.0.1"
    shared_memory_tracker.record_log(
        LogEntry(
            ip_address=ip,
            endpoint=request.url.path,
            status_code=int(response.status_code),
        )
    )
    return response


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    db_ok = False
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
            db_ok = True
    except Exception:
        db_ok = False
    return {"status": "ok", "database": "connected" if db_ok else "disconnected"}


app.include_router(auth_routes.router)
app.include_router(category_routes.router)
app.include_router(receipt_routes.router)
app.include_router(transaction_routes.router)
app.include_router(dashboard_routes.router)
app.include_router(audit_routes.router)
