"""Security middleware: API key auth and simple rate limiting.

When API_KEY is configured, requests must carry `X-API-Key` (or the
`token` query parameter). Rate limiting is a lightweight in-memory
sliding window per client IP / API key.
"""
import time
from collections import defaultdict, deque

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from ..config import settings
from ..services.limits import RATE_LIMIT_REQUESTS as LIMIT, RATE_LIMIT_WINDOW_SECONDS as WINDOW

# Per-key: deque of request timestamps
_hits = defaultdict(deque)


def _client_key(request: Request) -> str:
    key = request.headers.get("X-API-Key")
    if key:
        return f"key:{key}"
    return f"ip:{request.client.host if request.client else 'unknown'}"


def _is_rate_limited(key: str) -> bool:
    now = time.time()
    window = _hits[key]
    while window and now - window[0] > WINDOW:
        window.popleft()
    if len(window) >= LIMIT:
        return True
    window.append(now)
    return False


class SecurityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip auth/rate-limit for docs and health
        path = request.url.path
        if path in ("/docs", "/openapi.json", "/health") or path.startswith("/redoc"):
            return await call_next(request)

        if settings.api_key:
            provided = request.headers.get("X-API-Key") or request.query_params.get("token")
            if provided != settings.api_key:
                return JSONResponse({"detail": "Invalid API key"}, status_code=401)

        key = _client_key(request)
        if _is_rate_limited(key):
            return JSONResponse(
                {"detail": f"Rate limit exceeded: {LIMIT} requests per {WINDOW}s"},
                status_code=429,
            )

        return await call_next(request)
