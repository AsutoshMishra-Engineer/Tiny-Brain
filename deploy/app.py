# Tiny Brain: FastAPI inference service
# Endpoints: GET /health, POST /generate, POST /stream (server-sent events). Also serves the web UI.
#
# Environment variables (all optional):
#   CHECKPOINT_PATH, VOCAB_PATH, CORPUS_DIR   file locations (relative paths are from the project root)
#   ALLOWED_ORIGINS                           comma-separated CORS origins, default "*"
#   RATE_LIMIT_PER_MINUTE                     requests per client IP per minute, default 60 (0 = off)
#   TRUST_PROXY                               1 = take client IP from X-Forwarded-For (only behind a proxy)

import json
import logging
import os
import threading
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from typing import Optional

import torch
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.inference import ROOT, Answer, Engine

torch.set_num_threads(min(4, os.cpu_count() or 1))
log = logging.getLogger("tinybrain")
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

MAX_PROMPT_CHARS = 1000
MAX_TOKENS = 400
engine: Optional[Engine] = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    global engine
    engine = Engine()
    if engine.model_loaded:
        log.info("Tiny Brain loaded: %s parameters, %d knowledge entries",
                 f"{engine.info['parameters']:,}", len(engine.knowledge.pairs))
    else:
        log.error("Neural model NOT loaded (%s). Knowledge-base answers still work. "
                  "Train with: python -m src.train", engine.load_error)
    yield


app = FastAPI(title="Tiny Brain AI Engine", version="2.0.0", lifespan=lifespan,
              description="Self-hosted Transformer language model built from scratch.")

DEFAULT_ORIGINS = "https://tiny-brain.working-ai.workers.dev,http://localhost:8000,http://127.0.0.1:8000"
origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", DEFAULT_ORIGINS).split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False,
                   allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["*"])


# ---------- simple per-IP rate limit ----------
RATE_LIMIT = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
TRUST_PROXY = os.getenv("TRUST_PROXY", "1") == "1"  # default 1 behind Render/Cloudflare
_hits: dict = defaultdict(deque)
_hits_lock = threading.Lock()


def check_rate_limit(request: Request) -> None:
    if RATE_LIMIT <= 0:
        return
    ip = request.client.host if request.client else "unknown"
    if TRUST_PROXY:
        # The right-most entry is the address seen by our own proxy, which the client cannot forge.
        forwarded = request.headers.get("x-forwarded-for", "")
        ip = forwarded.split(",")[-1].strip() or ip
    now = time.monotonic()
    with _hits_lock:
        q = _hits[ip]
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= RATE_LIMIT:
            raise HTTPException(status_code=429, detail="Too many requests. Please wait a minute and try again.")
        q.append(now)


# ---------- schemas ----------
class GenerateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prompt: str = Field(..., max_length=MAX_PROMPT_CHARS, description="Your question or message")
    max_tokens: int = Field(default=200, ge=1, le=MAX_TOKENS, description="Maximum characters the model may generate")
    temperature: float = Field(default=0.0, ge=0.0, le=2.0, description="0 = most likely answer, higher = more varied")
    top_k: Optional[int] = Field(default=None, ge=1, le=100, description="Sample only from the k most likely characters")
    use_knowledge: bool = Field(default=True, description="Check the knowledge base before using the neural model")
    allow_generated: bool = Field(default=False, description="If no curated answer matches, return the neural model's "
                                                             "generated text instead of a fallback message")

    @field_validator("prompt")
    @classmethod
    def prompt_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("prompt must not be empty")
        return v


class GenerateResponse(BaseModel):
    prompt: str
    completion: str
    source: str = Field(description="'knowledge' (curated answer), 'model' (generated), or 'fallback'")
    tokens_generated: int
    matched_question: Optional[str] = None
    suggestions: list[str] = []
    parameters: int


def _response(req: GenerateRequest, a: Answer) -> GenerateResponse:
    return GenerateResponse(prompt=req.prompt, completion=a.completion, source=a.source,
                            tokens_generated=a.tokens_generated, matched_question=a.matched_question,
                            suggestions=a.suggestions, parameters=engine.info.get("parameters", 0))


# ---------- routes ----------
@app.get("/health")
def health_check():
    return {
        "status": "online" if engine.model_loaded else "degraded",
        "model_loaded": engine.model_loaded,
        "load_error": engine.load_error,
        "parameters": engine.info.get("parameters", 0),
        "knowledge_entries": len(engine.knowledge.pairs),
        "trained_at": engine.info.get("trained_at"),
        "device": "cpu",
    }


@app.post("/generate", response_model=GenerateResponse)
def generate_text(req: GenerateRequest, request: Request):
    check_rate_limit(request)
    try:
        a = engine.answer(req.prompt, req.max_tokens, req.temperature, req.top_k, req.use_knowledge,
                          req.allow_generated)
    except Exception:
        log.exception("generation failed")
        raise HTTPException(status_code=500, detail="Generation failed. Check the server log.")
    return _response(req, a)


@app.post("/stream")
def stream_text(req: GenerateRequest, request: Request):
    """Server-sent events: 'data: {"text": ...}' chunks, then 'data: {"done": true, ...metadata}'."""
    check_rate_limit(request)

    def events():
        try:
            for item in engine.stream(req.prompt, req.max_tokens, req.temperature, req.top_k, req.use_knowledge,
                                      req.allow_generated):
                if isinstance(item, Answer):
                    final = _response(req, item).model_dump()
                    yield f"data: {json.dumps({'done': True, **final})}\n\n"
                else:
                    yield f"data: {json.dumps({'text': item})}\n\n"
        except Exception:
            log.exception("streaming failed")
            yield f"data: {json.dumps({'error': 'Generation failed. Check the server log.'})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# Serve the web UI at http://localhost:8000 when the web folder is present.
WEB_DIR = ROOT / "web"
if WEB_DIR.is_dir():
    from fastapi.staticfiles import StaticFiles
    app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="web")
