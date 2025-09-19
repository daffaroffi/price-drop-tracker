"""PriceDrop Tracker — FastAPI backend entrypoint."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import init_db
from .routers import products
from .services.checker import checker
from .services.health import health_status


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    if settings.checker_enabled:
        checker.start()
    yield
    checker.stop()


app = FastAPI(
    title="PriceDrop Tracker API",
    version="0.1.0",
    description="Track product prices on Shopee & TikTok Shop, detect drops, "
                "and generate affiliate links.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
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
