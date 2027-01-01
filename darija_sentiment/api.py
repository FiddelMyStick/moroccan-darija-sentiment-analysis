"""FastAPI service for local Darija sentiment analysis."""

import hmac
import json
import os
import time
from collections import Counter
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Lock
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from . import __version__
from .baseline import ROOT
from .config import youtube_key
from .inference import ModelRegistry
from .rag import generate_summary
from .text import clean_text
from .youtube import fetch_comments, parse_video_id, youtube_page

LOG_DIR = Path(os.environ.get("LOG_DIR", ROOT / "logs"))
lock = Lock()
stats = {"requests": 0, "server_errors": 0, "latency_ms_total": 0, "statuses": Counter()}


@asynccontextmanager
async def lifespan(app):
    app.state.registry = ModelRegistry(include_finetuned=os.environ.get("INCLUDE_FINETUNED") == "1")
    yield


app = FastAPI(title="Moroccan Darija Sentiment", version=__version__, lifespan=lifespan)


def require_api_token(authorization: str | None = Header(default=None)):
    """Require a shared bearer token when one is configured for this service."""
    expected = os.environ.get("API_BEARER_TOKEN", "").strip()
    if not expected:
        return
    scheme, separator, supplied = (authorization or "").partition(" ")
    if (scheme.lower() != "bearer" or not separator
            or not hmac.compare_digest(supplied.strip(), expected)):
        raise HTTPException(status_code=401, detail="A valid bearer token is required")


class PredictionRequest(BaseModel):
    comments: list[str] | None = Field(default=None, max_length=500)
    video: str | None = None
    limit: int = Field(default=100, ge=1, le=500)
    generate_summary: bool = False
    theme_language: Literal["en", "fr"] = "en"


@app.middleware("http")
async def request_stats(request, call_next):
    start = time.monotonic()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        elapsed = (time.monotonic() - start) * 1000
        with lock:
            stats["requests"] += 1
            stats["server_errors"] += int(status >= 500)
            stats["latency_ms_total"] += elapsed
            stats["statuses"][str(status)] += 1


@app.get("/health")
def health():
    return {"status": "ok", "models_loaded": bool(getattr(app.state, "registry", None))}


@app.get("/stats", dependencies=[Depends(require_api_token)])
def service_stats():
    with lock:
        return {"requests": stats["requests"], "server_errors": stats["server_errors"],
                "mean_latency_ms": stats["latency_ms_total"] / max(stats["requests"], 1),
                "statuses": dict(stats["statuses"])}


@app.post("/v1/predict", dependencies=[Depends(require_api_token)])
def predict(request: PredictionRequest,
            youtube_api_key_override: str | None = Header(default=None, alias="X-YouTube-API-Key")):
    if (request.comments is None) == (request.video is None):
        raise HTTPException(422, "Provide comments or a video")
    texts = request.comments
    if request.video is not None:
        key = (youtube_api_key_override or "").strip() or youtube_key()
        if not key:
            raise HTTPException(503, "YouTube API key is not configured")
        try:
            rows = fetch_comments(parse_video_id(request.video), lambda v, t, s: youtube_page(key, v, t, s), request.limit)
            texts = [r["comment"] for r in rows]
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None
        except RuntimeError as exc:
            raise HTTPException(502, str(exc)) from None
    texts = [t for t in (texts or []) if clean_text(t)]
    if not texts:
        raise HTTPException(422, "No usable comments")
    report = app.state.registry.predict(texts)
    if request.generate_summary:
        base_url = os.environ.get("LLM_BASE_URL", "").strip()
        model = os.environ.get("LLM_MODEL", "").strip()
        if not (base_url and model):
            report["summary_error"] = "The optional LLM is not configured. Predictions are still available."
        else:
            try:
                report["generated_summary"] = generate_summary(report["predictions"], base_url, model,
                                                               request.theme_language)
            except (OSError, ValueError, TypeError, KeyError, IndexError):
                report["summary_error"] = "The optional LLM summary could not be completed. Predictions are still available."
    entry = {"timestamp": time.time(), "count": len(texts), "summary": report["summary"],
             "mean_length": sum(len(t) for t in texts) / len(texts),
             "arabic_fraction": sum(any("\u0600" <= c <= "\u06ff" for c in t) for t in texts) / len(texts)}
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with lock, (LOG_DIR / "predictions.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(entry) + "\n")
    return report
