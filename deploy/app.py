# Tiny Brain: FastAPI inference service
# Endpoints: GET /health, POST /generate, POST /stream (server-sent events). Also serves the web UI.
#
# Environment variables (all optional):
#   CHECKPOINT_PATH, VOCAB_PATH, CORPUS_DIR   file locations (relative paths are from the project root)
#   ALLOWED_ORIGINS                           comma-separated CORS origins, default "*"
#   RATE_LIMIT_PER_MINUTE                     requests per client IP per minute, default 60 (0 = off)
#   TRUST_PROXY                               1 = take client IP from X-Forwarded-For (only behind a proxy)

import hmac
import json
import logging
import os
import re
import threading
import time
import unicodedata
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal, Optional

import torch
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.inference import ROOT, Answer, Engine

torch.set_num_threads(min(4, os.cpu_count() or 1))
log = logging.getLogger("tinybrain")
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

MAX_PROMPT_CHARS = 1000
MAX_TOKENS = 400
# The web UI sends at most 14 history turns of 1200 characters each (about 20 KB of JSON).
MAX_HISTORY_TURNS = 40
MAX_HISTORY_TURN_CHARS = 8000
MAX_USER_NAME_CHARS = 40
MAX_BODY_BYTES = 256 * 1024
SESSION_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
engine: Optional[Engine] = None
_engine_ready = threading.Event()
_engine_init_error: Optional[str] = None
_PING_BODY = b'{"status":"ok"}'


def _load_engine() -> None:
    global engine, _engine_init_error
    try:
        eng = Engine()
        engine = eng
        if eng.model_loaded:
            log.info("Tiny Brain loaded: %s parameters, %d knowledge entries",
                     f"{eng.info['parameters']:,}", len(eng.knowledge.pairs))
        else:
            log.error("Neural model NOT loaded (%s). Knowledge-base answers still work. "
                      "Train with: python -m src.train", eng.load_error)
    except Exception as exc:
        _engine_init_error = str(exc)
        log.exception("Engine startup failed")
    finally:
        _engine_ready.set()


# Requests that arrive while the engine is still loading wait at most this long, so a burst of
# early requests cannot hold every worker thread forever.
ENGINE_WAIT_SECONDS = float(os.getenv("ENGINE_WAIT_SECONDS", "120"))


def _get_engine() -> Engine:
    if engine is not None:  # loaded (it is only assigned once fully constructed)
        return engine
    if not _engine_ready.wait(timeout=ENGINE_WAIT_SECONDS):
        raise HTTPException(status_code=503, detail="The engine is still starting. Please try again shortly.")
    if engine is None:
        raise HTTPException(status_code=503, detail=_engine_init_error or "Engine failed to initialize.")
    return engine


@asynccontextmanager
async def lifespan(_: FastAPI):
    global engine, _engine_init_error
    _engine_ready.clear()
    _engine_init_error = None
    loader = threading.Thread(target=_load_engine, name="engine-loader", daemon=True)
    loader.start()
    yield
    loader.join(timeout=5)


# The interactive API docs (/docs, /redoc, /openapi.json) map every route and schema for anyone,
# so they are off unless ENABLE_API_DOCS=1 is set (for local development).
_DOCS = os.getenv("ENABLE_API_DOCS", "0") == "1"
app = FastAPI(title="Tiny Brain AI Engine", version="2.0.0", lifespan=lifespan,
              description="Self-hosted Transformer language model built from scratch.",
              docs_url="/docs" if _DOCS else None, redoc_url="/redoc" if _DOCS else None,
              openapi_url="/openapi.json" if _DOCS else None)

DEFAULT_ORIGINS = "https://tiny-brain.working-ai.workers.dev,http://localhost:8000,http://127.0.0.1:8000"
origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", DEFAULT_ORIGINS).split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False,
                   allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["*"])


# ---------- security headers and request body size limit ----------
SECURITY_HEADERS = [
    (b"x-content-type-options", b"nosniff"),
    (b"x-frame-options", b"DENY"),
    (b"referrer-policy", b"strict-origin-when-cross-origin"),
    # Only directives that cannot break the UI's inline and CDN scripts: no framing, no plugins, no <base> hijack.
    (b"content-security-policy", b"frame-ancestors 'none'; object-src 'none'; base-uri 'self'"),
]


class SecurityMiddleware:
    """Adds security headers to every response and rejects request bodies over MAX_BODY_BYTES with 413,
    so an oversized JSON body is never parsed into memory."""

    def __init__(self, asgi_app):
        self.app = asgi_app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                present = {k.lower() for k, _ in headers}
                headers.extend((k, v) for k, v in SECURITY_HEADERS if k not in present)
                message = {**message, "headers": headers}
            await send(message)

        if scope.get("method") in ("POST", "PUT", "PATCH", "DELETE"):
            length = None
            for k, v in scope.get("headers", []):
                if k.lower() == b"content-length":
                    length = v
                    break
            if length is not None:
                try:
                    too_big = int(length) > MAX_BODY_BYTES
                except ValueError:
                    too_big = True
                if too_big:
                    await self._reject(send_with_headers)
                    return
            else:
                # No Content-Length (chunked upload): read with a cap, then replay the body.
                body = b""
                more = True
                while more:
                    message = await receive()
                    if message["type"] == "http.disconnect":
                        return
                    body += message.get("body", b"")
                    if len(body) > MAX_BODY_BYTES:
                        await self._reject(send_with_headers)
                        return
                    more = message.get("more_body", False)
                replayed = False

                async def replay():
                    nonlocal replayed
                    if not replayed:
                        replayed = True
                        return {"type": "http.request", "body": body, "more_body": False}
                    return await receive()

                await self.app(scope, replay, send_with_headers)
                return
        await self.app(scope, receive, send_with_headers)

    @staticmethod
    async def _reject(send):
        payload = json.dumps({"detail": "Request body too large."}).encode()
        await send({"type": "http.response.start", "status": 413,
                    "headers": [(b"content-type", b"application/json"),
                                (b"content-length", str(len(payload)).encode())]})
        await send({"type": "http.response.body", "body": payload})


app.add_middleware(SecurityMiddleware)


# ---------- simple per-IP rate limit ----------
RATE_LIMIT = int(os.getenv("RATE_LIMIT_PER_MINUTE", "25"))
TRUST_PROXY = os.getenv("TRUST_PROXY", "1") == "1"  # default 1 behind Render/Cloudflare
MAX_TRACKED_IPS = 5000
_hits: dict = defaultdict(deque)
_hits_lock = threading.Lock()


class SessionStore:
    MAX_SESSIONS = 200
    MAX_MESSAGES_PER_SESSION = 40

    def __init__(self, persistence_file: Optional[Path] = None):
        self.file = persistence_file
        self.lock = threading.Lock()
        self.conversations: dict[str, dict] = {}
        self.load()

    def load(self):
        if self.file and self.file.exists():
            try:
                data = json.loads(self.file.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    self.conversations = data
                    self._prune_locked()
            except Exception:
                self.conversations = {}

    def _prune_locked(self):
        if len(self.conversations) > self.MAX_SESSIONS:
            # Keep only the newest MAX_SESSIONS by updated_at to prevent memory/disk exhaustion
            ordered = sorted(
                self.conversations.items(),
                key=lambda item: item[1].get("updated_at", 0),
                reverse=True,
            )[: self.MAX_SESSIONS]
            self.conversations = dict(ordered)

    def save(self):
        if self.file:
            try:
                self.file.parent.mkdir(parents=True, exist_ok=True)
                tmp = self.file.with_suffix(".tmp")
                tmp.write_text(json.dumps(self.conversations), encoding="utf-8")
                os.replace(tmp, self.file)
            except Exception:
                pass

    def add_turn(self, session_id: str, prompt: str, completion: str) -> list[dict]:
        with self.lock:
            now = time.time()
            if session_id not in self.conversations:
                title = prompt.strip()
                title = re.sub(r"^(?:what is|how do you|how to|explain|tell me about)\s+", "", title, flags=re.I)
                title = title[:40].strip().rstrip("?.!").capitalize()
                self.conversations[session_id] = {
                    "id": session_id,
                    "title": title or "New Conversation",
                    "created_at": now,
                    "updated_at": now,
                    "messages": [],
                }
            c = self.conversations[session_id]
            c["messages"].append({"role": "user", "content": prompt[:MAX_PROMPT_CHARS], "timestamp": now})
            c["messages"].append({"role": "assistant", "content": completion[:4000], "timestamp": now})
            c["messages"] = c["messages"][-self.MAX_MESSAGES_PER_SESSION:]
            c["updated_at"] = now
            self._prune_locked()
            self.save()
            return [{"role": m["role"], "content": m["content"]} for m in c["messages"][-6:]]

    def get_history(self, session_id: str, max_turns: int = 3) -> list[dict]:
        with self.lock:
            if session_id not in self.conversations:
                return []
            msgs = self.conversations[session_id]["messages"]
            return [{"role": m["role"], "content": m["content"]} for m in msgs[-(max_turns * 2):]]

    def list_conversations(self, limit: int = 30) -> list[dict]:
        with self.lock:
            convs = [
                {
                    "id": c["id"],
                    "title": c["title"],
                    "created_at": c["created_at"],
                    "updated_at": c["updated_at"],
                    "message_count": len(c["messages"]),
                }
                for c in self.conversations.values()
            ]
            convs.sort(key=lambda x: x["updated_at"], reverse=True)
            return convs[:limit]

    def get_conversation(self, session_id: str) -> Optional[dict]:
        with self.lock:
            return self.conversations.get(session_id)

    def delete_conversation(self, session_id: str) -> bool:
        with self.lock:
            if session_id in self.conversations:
                del self.conversations[session_id]
                self.save()
                return True
            return False

    def clear_conversation(self, session_id: str) -> bool:
        with self.lock:
            if session_id in self.conversations:
                self.conversations[session_id]["messages"] = []
                self.conversations[session_id]["updated_at"] = time.time()
                self.save()
                return True
            return False


# Turns of the current chat passed to the engine, so follow-ups stay on topic until the user ends the chat.
CHAT_CONTEXT_TURNS = 8
DATA_DIR = ROOT / "data"
session_store = SessionStore(DATA_DIR / "sessions.json")


def client_ip(request: Request) -> str:
    ip = request.client.host if request.client else "unknown"
    if TRUST_PROXY:
        # The right-most entry is the address seen by our own proxy, which the client cannot forge.
        forwarded = request.headers.get("x-forwarded-for", "")
        ip = forwarded.split(",")[-1].strip() or ip
    return ip


# The store keeps only the newest MAX_SESSIONS chats, so one client creating thousands of new
# session IDs could push every other user's saved chat out. New sessions are therefore limited per
# client address; turns of a chat that already exists are always saved.
NEW_SESSIONS_PER_HOUR = int(os.getenv("NEW_SESSIONS_PER_HOUR", "30"))
_new_sessions: dict = defaultdict(deque)
_new_sessions_lock = threading.Lock()


def may_save_session(request: Optional[Request], session_id: Optional[str]) -> bool:
    if not session_id:
        return False
    if request is None or NEW_SESSIONS_PER_HOUR <= 0 or session_store.get_conversation(session_id) is not None:
        return True
    ip = client_ip(request)
    now = time.monotonic()
    with _new_sessions_lock:
        if len(_new_sessions) > MAX_TRACKED_IPS:
            for k in [k for k, dq in _new_sessions.items() if not dq or now - dq[-1] > 3600]:
                del _new_sessions[k]
        q = _new_sessions[ip]
        while q and now - q[0] > 3600:
            q.popleft()
        if len(q) >= NEW_SESSIONS_PER_HOUR:
            return False  # still answered, just not stored server-side
        q.append(now)
        return True


def check_rate_limit(request: Optional[Request]) -> None:
    if RATE_LIMIT <= 0 or request is None:
        return
    ip = client_ip(request)
    now = time.monotonic()
    with _hits_lock:
        if len(_hits) > MAX_TRACKED_IPS:
            stale = [k for k, dq in _hits.items() if not dq or now - dq[-1] > 60]
            for k in stale:
                del _hits[k]
        q = _hits[ip]
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= RATE_LIMIT:
            raise HTTPException(status_code=429, detail="Too many requests. Please wait a minute and try again.")
        q.append(now)


# ---------- schemas ----------
class HistoryTurn(BaseModel):
    """One prior chat turn. Only user and assistant turns are accepted, so a client cannot inject
    other roles, and each turn is size-limited."""
    model_config = ConfigDict(extra="ignore")

    role: Literal["user", "assistant"]
    content: str = Field(..., max_length=MAX_HISTORY_TURN_CHARS)


class GenerateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prompt: str = Field(..., max_length=MAX_PROMPT_CHARS, description="Your question or message")
    max_tokens: int = Field(default=200, ge=1, le=MAX_TOKENS, description="Maximum characters the model may generate")
    temperature: float = Field(default=0.0, ge=0.0, le=2.0, description="0 = most likely answer, higher = more varied")
    top_k: Optional[int] = Field(default=None, ge=1, le=100, description="Sample only from the k most likely characters")
    use_knowledge: bool = Field(default=True, description="Check the knowledge base before using the neural model")
    allow_generated: bool = Field(default=False, description="If no curated answer matches, return the neural model's "
                                                             "generated text instead of a fallback message")
    history: list[HistoryTurn] = Field(default_factory=list, max_length=MAX_HISTORY_TURNS,
                                       description="Prior conversation turns for context")
    session_id: Optional[str] = Field(default=None, description="Client session ID for conversational memory")
    user_name: Optional[str] = Field(default=None, max_length=200, description="Name of the authenticated user")
    simple_mode: bool = Field(default=False, description="Return beginner-friendly simplified explanations when available")

    @field_validator("prompt")
    @classmethod
    def prompt_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("prompt must not be empty")
        return v

    @field_validator("session_id")
    @classmethod
    def validate_session_id(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        if not SESSION_ID_RE.match(v):
            raise ValueError("session_id must be 1 to 64 characters from [A-Za-z0-9_-]")
        return v

    @field_validator("user_name")
    @classmethod
    def clean_user_name(cls, v: Optional[str]) -> Optional[str]:
        # The name is echoed into greetings, so keep it to one short line of plain name characters:
        # no newlines, markdown or markup that could reshape the answer.
        if v is None:
            return None
        # Letters, digits and combining marks (the vowel signs of Hindi and other Indic scripts,
        # so "Ashu" in Devanagari keeps its matras), plus space . ' -; everything else becomes a space.
        cleaned = "".join(ch if (ch.isalnum() or unicodedata.category(ch).startswith("M") or ch in " .'-") else " "
                          for ch in v)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()[:MAX_USER_NAME_CHARS].strip()
        return cleaned or None

    def history_dicts(self) -> list[dict]:
        return [{"role": t.role, "content": t.content} for t in self.history]


class GenerateResponse(BaseModel):
    prompt: str
    completion: str
    source: str = Field(description="'knowledge' (curated answer), 'model' (generated), 'tool' (agent tool), or 'fallback'")
    tokens_generated: int
    matched_question: Optional[str] = None
    suggestions: list[str] = []
    parameters: int
    tool_used: Optional[str] = None
    latency_ms: float = 0.0
    resolved_prompt: Optional[str] = None
    corrected_prompt: Optional[str] = Field(default=None, description="The question after spelling correction; "
                                                                       "set only when autocorrect changed it")


def _response(req: GenerateRequest, a: Answer, eng: Engine) -> GenerateResponse:
    return GenerateResponse(prompt=req.prompt, completion=a.completion, source=a.source,
                            tokens_generated=a.tokens_generated, matched_question=a.matched_question,
                            suggestions=a.suggestions, parameters=eng.info.get("parameters", 0),
                            tool_used=a.tool_used, latency_ms=a.latency_ms, resolved_prompt=a.resolved_prompt,
                            corrected_prompt=getattr(a, "corrected_prompt", None))


# ---------- routes ----------
@app.api_route("/ping", methods=["GET", "HEAD"])
def ping():
    return Response(content=_PING_BODY, media_type="application/json",
                    headers={"Cache-Control": "no-store"})


@app.api_route("/health", methods=["GET", "HEAD"])
def health_check():
    eng = _get_engine()
    return {
        "status": "online" if eng.model_loaded else "degraded",
        "model_loaded": eng.model_loaded,
        "load_error": eng.load_error,
        "parameters": eng.info.get("parameters", 0),
        "knowledge_entries": len(eng.knowledge.pairs),
        "trained_at": eng.info.get("trained_at"),
        "device": "cpu",
    }


@app.post("/generate", response_model=GenerateResponse)
def generate_text(req: GenerateRequest, request: Request):
    check_rate_limit(request)
    eng = _get_engine()
    # Prefer client-supplied history (carries bucket anchor context & restored older chats),
    # falling back to server session_store for stateless/API callers using session_id alone.
    hist = req.history_dicts()
    if not hist and req.session_id:
        hist = session_store.get_history(req.session_id, max_turns=CHAT_CONTEXT_TURNS)
    try:
        a = eng.answer(req.prompt, req.max_tokens, req.temperature, req.top_k, req.use_knowledge,
                       req.allow_generated, history=hist, user_name=req.user_name,
                       simple_mode=req.simple_mode)
    except Exception:
        log.exception("generation failed")
        raise HTTPException(status_code=500, detail="Generation failed. Check the server log.")
    if may_save_session(request, req.session_id):
        session_store.add_turn(req.session_id, req.prompt, a.completion)
    return _response(req, a, eng)


@app.post("/stream")
def stream_text(req: GenerateRequest, request: Request):
    """Server-sent events: 'data: {"text": ...}' chunks, then 'data: {"done": true, ...metadata}'."""
    check_rate_limit(request)
    eng = _get_engine()
    hist = req.history_dicts()
    if not hist and req.session_id:
        hist = session_store.get_history(req.session_id, max_turns=CHAT_CONTEXT_TURNS)

    def events():
        try:
            last_ans = None
            for item in eng.stream(req.prompt, req.max_tokens, req.temperature, req.top_k, req.use_knowledge,
                                   req.allow_generated, history=hist, user_name=req.user_name,
                                   simple_mode=req.simple_mode):
                if isinstance(item, Answer):
                    last_ans = item
                    final = _response(req, item, eng).model_dump()
                    yield f"data: {json.dumps({'done': True, **final})}\n\n"
                else:
                    yield f"data: {json.dumps({'text': item})}\n\n"
            if last_ans and may_save_session(request, req.session_id):
                session_store.add_turn(req.session_id, req.prompt, last_ans.completion)
        except Exception:
            log.exception("streaming failed")
            yield f"data: {json.dumps({'error': 'Generation failed. Check the server log.'})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# ---------- conversation persistence routes ----------
# A session ID is the only key to a conversation, so it works like a password: knowing it lets
# you read that chat. The full list therefore must never be public, or anyone could read every
# user's chats. Listing needs the ADMIN_TOKEN environment variable and a matching X-Admin-Token
# header; without ADMIN_TOKEN set, listing is disabled.
def require_admin(request: Request) -> None:
    expected = os.getenv("ADMIN_TOKEN", "")
    given = request.headers.get("x-admin-token", "")
    if not expected or not hmac.compare_digest(given.encode(), expected.encode()):
        raise HTTPException(status_code=403, detail="Listing conversations requires an admin token.")


def require_session_id(session_id: str) -> None:
    if not SESSION_ID_RE.match(session_id):
        raise HTTPException(status_code=400, detail="Invalid session_id format")


@app.get("/conversations")
def list_conversations(request: Request, limit: int = 30):
    require_admin(request)
    limit = max(1, min(limit, SessionStore.MAX_SESSIONS))
    return {"conversations": session_store.list_conversations(limit=limit)}


@app.get("/conversations/{session_id}")
def get_conversation(session_id: str):
    require_session_id(session_id)
    c = session_store.get_conversation(session_id)
    if not c:
        return {"id": session_id, "messages": [], "title": "New Conversation"}
    return c


@app.delete("/conversations/{session_id}")
def delete_conversation(session_id: str):
    require_session_id(session_id)
    if not session_store.delete_conversation(session_id):
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"status": "deleted", "id": session_id}


@app.post("/conversations/{session_id}/clear")
def clear_conversation(session_id: str):
    require_session_id(session_id)
    session_store.clear_conversation(session_id)
    return {"status": "cleared", "id": session_id}


# This server has no user database, so it cannot check passwords. The old handlers returned a
# token for any email and any password, which let anyone "sign in" as anyone. They now answer
# 501 Not Implemented; the web UI treats 501 as "accounts not configured" and uses its local
# offline accounts, which do check the password.
ACCOUNTS_NOT_CONFIGURED = "Accounts are not configured on this server."


# Request shapes for a future real account backend (the web UI already enforces the same rules).
class AuthSignupRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")
    email: str = Field(..., max_length=254)
    password: str = Field(..., min_length=6, max_length=256)
    name: Optional[str] = Field(default=None, max_length=100)


class AuthSigninRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")
    email: str = Field(..., max_length=254)
    password: str = Field(..., min_length=6, max_length=256)


@app.post("/auth/signup", status_code=501)
def auth_signup():
    raise HTTPException(status_code=501, detail=ACCOUNTS_NOT_CONFIGURED)


@app.post("/auth/signin", status_code=501)
def auth_signin():
    raise HTTPException(status_code=501, detail=ACCOUNTS_NOT_CONFIGURED)


@app.post("/auth/signout")
def auth_signout():
    return {"status": "ok"}


@app.get("/auth/user")
def auth_user():
    return {
        "user": None,
        "mode": "guest",
        "supabase_configured": bool(os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_KEY")),
    }


# Serve the web UI at http://localhost:8000 when the web folder is present.
WEB_DIR = ROOT / "web"
if WEB_DIR.is_dir():
    from fastapi.staticfiles import StaticFiles
    app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="web")
