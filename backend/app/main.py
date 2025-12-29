"""PriceDrop Tracker — FastAPI backend entrypoint."""
import logging
from contextlib import asynccontextmanager

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import settings
from .db import init_db
from .middleware.logging import RequestLoggingMiddleware
from .middleware.security import SecurityMiddleware
from .routers import products, stats
from .services.checker import checker
from .services.health import health_status
from .version import __version__


logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    if settings.checker_enabled:
        checker.start()
    yield
    checker.stop()


app = FastAPI(
    title="PriceDrop Tracker API",
    version=__version__,
    description="Track product prices on Shopee & TikTok Shop, detect drops, "
                "and generate affiliate links.",
    lifespan=lifespan,
)

app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(SecurityMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "app": "PriceDrop Tracker API",
        "docs": "/docs",
        "endpoints": [
            "POST /api/products",
            "GET  /api/products",
            "GET  /api/products/{id}",
            "GET  /api/products/{id}/history",
            "PUT  /api/products/{id}/target",
            "DELETE /api/products/{id}/target",
            "POST /api/products/{id}/affiliate",
            "DELETE /api/products/{id}",
        ],
    }


@app.get("/health")
def health():
    return health_status()


app.include_router(products.router)
app.include_router(stats.router)

# Web dashboard (served at /dashboard)
_dashboard_dir = Path(__file__).resolve().parent.parent.parent / "web"
if _dashboard_dir.exists():
    app.mount("/dashboard", StaticFiles(directory=str(_dashboard_dir), html=True), name="dashboard")
