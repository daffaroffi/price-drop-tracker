"""PriceDrop Tracker — FastAPI backend entrypoint."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import init_db
from .routers import products


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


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


app.include_router(products.router)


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
            "POST /api/products/{id}/affiliate",
        ],
    }
