"""Appwrite Function entrypoint: runs the FastAPI app (app/main.py) behind Appwrite's HTTP gateway.

Appwrite calls `main(context)` once per HTTP request. This file converts that request into an ASGI
request, passes it to FastAPI, and converts the ASGI response back into `context.res`.
"""
import os
import sys
from pathlib import Path

# The function's root directory (apps/backend) must be importable so `import app` works.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Defaults that work out of the box; override them in Appwrite > Settings > Variables.
os.environ.setdefault("MODEL_ARTIFACT_PATH", str(ROOT / "data" / "model" / "model_artifact.json"))
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/predictions.db")  # /tmp is the only writable place, and is NOT persistent

from app.core.config import get_settings  # noqa: E402
from app.main import app, init_state  # noqa: E402

_ready = False


def _ensure_ready() -> None:
    """One-time startup (tables + model loading), reused while the runtime stays warm."""
    global _ready
    if not _ready:
        init_state(app, get_settings())
        _ready = True


def _pick(req, *names, default=None):
    for name in names:
        value = getattr(req, name, None)
        if value is not None:
            return value
    return default


def _body_bytes(req) -> bytes:
    value = _pick(req, "body_binary", "bodyBinary", "body_raw", "bodyRaw", "body_text", "bodyText", default=b"")
    if isinstance(value, str):
        return value.encode("utf-8")
    return bytes(value or b"")


async def main(context):
    try:
        _ensure_ready()
    except Exception as exc:  # e.g. database unreachable, artifact missing
        context.error(f"Startup failed: {exc!r}")
        return context.res.json({"detail": {"code": "startup_failed", "message": str(exc)}}, 500)

    req = context.req
    headers = {str(k).lower(): str(v) for k, v in (req.headers or {}).items()}
    path = req.path or "/"
    query = _pick(req, "query_string", "queryString", default="") or ""
    body = _body_bytes(req)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": req.method,
        "scheme": "https",
        "path": path,
        "raw_path": path.encode("utf-8"),
        "query_string": query.encode("utf-8"),
        "root_path": "",
        "headers": [(k.encode("latin-1"), v.encode("latin-1")) for k, v in headers.items()],
        "client": ("0.0.0.0", 0),
        "server": (headers.get("host", "localhost"), 443),
    }

    received = False
    status, out_headers, chunks = 500, {}, []

    async def receive():
        nonlocal received
        if received:
            return {"type": "http.disconnect"}
        received = True
        return {"type": "http.request", "body": body, "more_body": False}

    async def send(message):
        nonlocal status, out_headers
        if message["type"] == "http.response.start":
            status = message["status"]
            out_headers = {k.decode("latin-1"): v.decode("latin-1") for k, v in message.get("headers", [])}
        elif message["type"] == "http.response.body":
            chunks.append(message.get("body", b""))

    await app(scope, receive, send)

    out_headers.pop("content-length", None)  # Appwrite computes it
    return context.res.binary(b"".join(chunks), status, out_headers)
