"""HTTP response security policies for the API."""

from fastapi import FastAPI, Request


CONTENT_SECURITY_POLICY = (
    "default-src 'self'; "
    "base-uri 'self'; "
    "object-src 'none'; "
    "frame-ancestors 'none'; "
    "form-action 'self'; "
    "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "img-src 'self' data:; "
    "font-src 'self' data: https://cdn.jsdelivr.net; "
    "connect-src 'self'"
)
CLIENT_CACHE_MAX_AGE_SECONDS = 60


def _is_authentication_path(path: str) -> bool:
    return path == "/api/auth" or path.startswith("/api/auth/")


def install_security_headers(app: FastAPI) -> None:
    """Attach baseline security and private-response cache headers."""

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)

        response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = (
            "camera=(), geolocation=(), microphone=()"
        )
        if (
            request.url.path.startswith("/api/")
            and not _is_authentication_path(request.url.path)
            and request.method in {"GET", "HEAD"}
        ):
            response.headers["Cache-Control"] = (
                f"private, max-age={CLIENT_CACHE_MAX_AGE_SECONDS}"
            )
        else:
            response.headers["Cache-Control"] = "no-store"
            response.headers["Pragma"] = "no-cache"

        # Only send HSTS when the request is known to use HTTPS. When TLS
        # terminates at a proxy, configure trusted proxy headers in Uvicorn.
        if request.url.scheme == "https":
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains"
            )

        # Rate limiting belongs here as a separate middleware once a shared
        # storage backend and per-route policy have been selected.
        return response
