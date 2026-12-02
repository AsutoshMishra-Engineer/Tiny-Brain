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
import re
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
                self.file.write_text(json.dumps(self.conversations), encoding="utf-8")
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


def check_rate_limit(request: Optional[Request]) -> None:
    if RATE_LIMIT <= 0 or request is None:
        return
    ip = request.client.host if request.client else "unknown"
    if TRUST_PROXY:
        # The right-most entry is the address seen by our own proxy, which the client cannot forge.
        forwarded = request.headers.get("x-forwarded-for", "")
        ip = forwarded.split(",")[-1].strip() or ip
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
class GenerateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prompt: str = Field(..., max_length=MAX_PROMPT_CHARS, description="Your question or message")
    max_tokens: int = Field(default=200, ge=1, le=MAX_TOKENS, description="Maximum characters the model may generate")
    temperature: float = Field(default=0.0, ge=0.0, le=2.0, description="0 = most likely answer, higher = more varied")
    top_k: Optional[int] = Field(default=None, ge=1, le=100, description="Sample only from the k most likely characters")
    use_knowledge: bool = Field(default=True, description="Check the knowledge base before using the neural model")
    allow_generated: bool = Field(default=False, description="If no curated answer matches, return the neural model's "
                                                             "generated text instead of a fallback message")
    history: list[dict] = Field(default_factory=list, description="Prior conversation turns for context")
    session_id: Optional[str] = Field(default=None, description="Client session ID for conversational memory")
    user_name: Optional[str] = Field(default=None, description="Name of the authenticated user")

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
        if not (1 <= len(v) <= 64) or not re.match(r"^[A-Za-z0-9_-]+$", v):
            raise ValueError("session_id must be 1 to 64 characters from [A-Za-z0-9_-]")
        return v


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


def _response(req: GenerateRequest, a: Answer) -> GenerateResponse:
    return GenerateResponse(prompt=req.prompt, completion=a.completion, source=a.source,
                            tokens_generated=a.tokens_generated, matched_question=a.matched_question,
                            suggestions=a.suggestions, parameters=engine.info.get("parameters", 0),
                            tool_used=a.tool_used, latency_ms=a.latency_ms, resolved_prompt=a.resolved_prompt)


# ---------- routes ----------
@app.api_route("/ping", methods=["GET", "HEAD"])
def ping():
    return {"status": "ok"}


@app.api_route("/health", methods=["GET", "HEAD"])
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
    # Prefer client-supplied history (carries bucket anchor context & restored older chats),
    # falling back to server session_store for stateless/API callers using session_id alone.
    hist = req.history
    if not hist and req.session_id:
        hist = session_store.get_history(req.session_id, max_turns=CHAT_CONTEXT_TURNS)
    try:
        a = engine.answer(req.prompt, req.max_tokens, req.temperature, req.top_k, req.use_knowledge,
                          req.allow_generated, history=hist, user_name=req.user_name)
    except Exception:
        log.exception("generation failed")
        raise HTTPException(status_code=500, detail="Generation failed. Check the server log.")
    if req.session_id:
        session_store.add_turn(req.session_id, req.prompt, a.completion)
    return _response(req, a)


@app.post("/stream")
def stream_text(req: GenerateRequest, request: Request):
    """Server-sent events: 'data: {"text": ...}' chunks, then 'data: {"done": true, ...metadata}'."""
    check_rate_limit(request)
    hist = req.history
    if not hist and req.session_id:
        hist = session_store.get_history(req.session_id, max_turns=CHAT_CONTEXT_TURNS)

    def events():
        try:
            last_ans = None
            for item in engine.stream(req.prompt, req.max_tokens, req.temperature, req.top_k, req.use_knowledge,
                                      req.allow_generated, history=hist, user_name=req.user_name):
                if isinstance(item, Answer):
                    last_ans = item
                    final = _response(req, item).model_dump()
                    yield f"data: {json.dumps({'done': True, **final})}\n\n"
                else:
                    yield f"data: {json.dumps({'text': item})}\n\n"
            if req.session_id and last_ans:
                session_store.add_turn(req.session_id, req.prompt, last_ans.completion)
        except Exception:
            log.exception("streaming failed")
            yield f"data: {json.dumps({'error': 'Generation failed. Check the server log.'})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# ---------- conversation persistence routes ----------
@app.get("/conversations")
def list_conversations(limit: int = 30):
    return {"conversations": session_store.list_conversations(limit=limit)}


@app.get("/conversations/{session_id}")
def get_conversation(session_id: str):
    if not (1 <= len(session_id) <= 64) or not re.match(r"^[A-Za-z0-9_-]+$", session_id):
        raise HTTPException(status_code=400, detail="Invalid session_id format")
    c = session_store.get_conversation(session_id)
    if not c:
        return {"id": session_id, "messages": [], "title": "New Conversation"}
    return c


@app.delete("/conversations/{session_id}")
def delete_conversation(session_id: str):
    if not session_store.delete_conversation(session_id):
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"status": "deleted", "id": session_id}


@app.post("/conversations/{session_id}/clear")
def clear_conversation(session_id: str):
    session_store.clear_conversation(session_id)
    return {"status": "cleared", "id": session_id}


class AuthSignupRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")
    email: str
    password: str = Field(..., min_length=6)
    name: Optional[str] = None


class AuthSigninRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")
    email: str
    password: str = Field(..., min_length=6)


@app.post("/auth/signup")
def auth_signup(req: AuthSignupRequest):
    display_name = req.name.strip() if req.name and req.name.strip() else req.email.split("@")[0]
    token = f"tok_{int(time.time())}_{os.urandom(6).hex()}"
    return {
        "access_token": token,
        "token": token,
        "user": {"email": req.email.lower(), "name": display_name},
        "message": "Account created successfully."
    }


@app.post("/auth/signin")
def auth_signin(req: AuthSigninRequest):
    display_name = req.email.split("@")[0]
    token = f"tok_{int(time.time())}_{os.urandom(6).hex()}"
    return {
        "access_token": token,
        "token": token,
        "user": {"email": req.email.lower(), "name": display_name}
    }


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
