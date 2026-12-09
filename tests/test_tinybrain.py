"""
Tiny Brain test suite. Run from the project folder:
    venv/Scripts/python.exe -m pytest -q
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest
import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.dataset import get_batch, load_training_text, split_train_val  # noqa: E402
from src.inference import Engine  # noqa: E402
from src.knowledge import KnowledgeBase, parse_corpus_text  # noqa: E402
from src.model import TinyBrain  # noqa: E402
from src.tokenizer import Tokenizer, normalize_text  # noqa: E402

CORPUS = ROOT / "data" / "corpus"
CHECKPOINT = ROOT / "checkpoints" / "best_model.pt"


# ---------------------------------------------------------------- tokenizer
@pytest.fixture(scope="module")
def tok():
    t = Tokenizer()
    t.fit_printable()
    return t


def test_vocab_covers_all_printable_ascii(tok):
    assert tok.vocab_size == 100  # 4 special + newline + 95 printable
    for c in "jqJXZ0123456789'\"%+*/{}":
        assert c in tok.char_to_id


def test_roundtrip(tok):
    s = "Human: What's 2+2? {x}\nTiny Brain: 4!"
    assert tok.decode(tok.encode(s)) == s


def test_unicode_is_folded_to_ascii(tok):
    assert tok.decode(tok.encode("caf\u00e9 \u201cquoted\u201d \u2014 it\u2019s")) == 'cafe "quoted" - it\'s'


def test_unknown_chars_become_unk(tok):
    ids = tok.encode("a\U0001F600b")
    assert ids[1] == tok.unk_id and tok.decode(ids) == "ab"


def test_save_to_bare_filename(tmp_path, tok, monkeypatch):
    monkeypatch.chdir(tmp_path)
    tok.save("vocab.json")
    assert Tokenizer("vocab.json").char_to_id == tok.char_to_id


def test_encode_without_vocab_raises():
    with pytest.raises(ValueError):
        Tokenizer().encode("a")


# ---------------------------------------------------------------- model
@pytest.fixture(scope="module")
def small_model():
    torch.manual_seed(0)
    return TinyBrain(vocab_size=100, block_size=32, d_model=32, n_head=4, n_layer=2, dropout=0.0).eval()


def test_forward_shapes_and_loss(small_model):
    x = torch.randint(0, 100, (2, 10))
    logits, loss = small_model(x, targets=x)
    assert logits.shape == (2, 10, 100) and loss.ndim == 0


def test_causal_mask_no_future_leak(small_model):
    x = torch.randint(0, 100, (1, 20))
    y = x.clone()
    y[0, 12:] = (y[0, 12:] + 1) % 100
    a, _ = small_model(x)
    b, _ = small_model(y)
    assert torch.allclose(a[0, :12], b[0, :12], atol=1e-5)


def test_long_input_is_cropped(small_model):
    logits, _ = small_model(torch.zeros(1, 50, dtype=torch.long))
    assert logits.shape[1] == 32


def test_empty_input_rejected(small_model):
    with pytest.raises(ValueError):
        small_model(torch.zeros(1, 0, dtype=torch.long))
    with pytest.raises(ValueError):
        small_model.generate(torch.zeros(1, 0, dtype=torch.long), 3)


def test_bad_head_count_rejected():
    with pytest.raises(AssertionError):
        TinyBrain(vocab_size=10, d_model=30, n_head=4)


@pytest.mark.parametrize("top_k", [None, 1, 5, 100, 10_000])
@pytest.mark.parametrize("temperature", [0.0, 1e-6, 0.7, 2.0])
def test_generate_parameter_grid(small_model, temperature, top_k):
    x = torch.tensor([[1, 2, 3]])
    out = small_model.generate(x, 5, temperature=temperature, top_k=top_k)
    assert out.shape == (1, 8)


def test_generate_zero_tokens_and_greedy_determinism(small_model):
    x = torch.tensor([[1, 2, 3]])
    assert torch.equal(small_model.generate(x, 0), x)
    assert torch.equal(small_model.generate(x, 10, 0.0), small_model.generate(x, 10, 0.0))


def test_generate_stops_on_stop_token(small_model):
    x = torch.tensor([[1, 2, 3]])
    first = small_model.generate(x, 1, 0.0)[0, -1].item()
    out = small_model.generate(x, 20, 0.0, stop_ids=[first])
    assert out.shape[1] == 4 and out[0, -1].item() == first


def test_old_checkpoint_with_mask_buffer_loads(small_model):
    state = dict(small_model.state_dict())
    state["blocks.0.attn.causal_mask"] = torch.ones(1, 1, 32, 32)
    cfg = {"vocab_size": 100, "block_size": 32, "d_model": 32, "n_head": 4, "n_layer": 2}
    TinyBrain.from_checkpoint({"config": cfg, "model_state_dict": state})


# ---------------------------------------------------------------- dataset
def test_training_text_fills_placeholders_and_drops_comments(tmp_path):
    sample = tmp_path / "sample.txt"
    sample.write_text("# comment line\nHuman: test\nTiny Brain: Loaded {params} items.\n", encoding="utf-8")
    text = load_training_text(tmp_path, {"params": "123", "layers": 4, "heads": 6, "d_model": 1, "block_size": 2})
    assert "{params}" not in text and "123" in text
    assert not any(line.startswith("#") for line in text.splitlines())


def test_split_and_batches():
    data = torch.arange(10_000)
    train, val = split_train_val(data, 0.1)
    assert len(train) + len(val) == 10_000 and 500 <= len(val) <= 1500
    x, y = get_batch(train, 4, 16)
    assert x.shape == (4, 16) and torch.equal(x[:, 1:], y[:, :-1])
    with pytest.raises(ValueError):
        get_batch(torch.arange(10), 2, 10)


# ---------------------------------------------------------------- knowledge base
@pytest.fixture(scope="module")
def kb():
    facts = {"params": "1,000", "layers": 4, "heads": 6, "d_model": 192, "block_size": 128, "vocab_size": 100}
    return KnowledgeBase.from_directory(CORPUS, facts=facts)


def test_corpus_parses_many_pairs(kb):
    assert len(kb.pairs) >= 300


def test_parser_ignores_unpaired_lines():
    pairs = parse_corpus_text("Human: a\nHuman: b\nTiny Brain: B\nTiny Brain: orphan\nplain text")
    assert [(p.question, p.answer) for p in pairs] == [("b", "B")]


@pytest.mark.parametrize("prompt, expected_question", [
    ("hi", "hi"),
    ("HIIIII!!!", "hi"),
    ("Hello, what is backpropagation?", "What is backpropagation?"),
    ("yo what is attention", "What is attention?"),
    ("explain softmax", "What is softmax?"),
    ("what is relu", "What is ReLU?"),
    ("what is the history of AI", "What is the history of AI?"),
    ("what is ml", "What is machine learning?"),
    ("who made you", "Who built you?"),
    ("how are you?", "How are you?"),
    ("thank you so much", "thanks"),
    ("difference between list and tuple", "What is the difference between a list and a tuple?"),
    ("capital of japan", "What is the capital of Japan?"),
    ("what are you good at", "What are you good at?"),
    ("capital city of brazil?", "What is the capital of Brazil?"),
    ("why sky is blue", "Why is the sky blue?"),
    ("what is overfitting and how to avoid it", "How do I prevent overfitting?"),
    ("Human: hi\nTiny Brain: hello\nHuman: what is a cnn", "What is a CNN?"),
    ("process vs thread", "What is the difference between a process and a thread?"),
    ("list vs tuple", "What is the difference between a list and a tuple?"),
    ("docker vs vm", "What is the difference between a container and a virtual machine?"),
    ("clusterip vs nodeport", "What is the difference between ClusterIP, NodePort, and LoadBalancer services?"),
    ("how does https work", "What is the difference between HTTP and HTTPS?"),
    ("what is a transformer model", "What is a transformer?"),
    ("what is 3nf", "What is third normal form (3NF)?"),
    ("what is hpa", "How does the Horizontal Pod Autoscaler (HPA) work?"),
    ("linux file permissions", "What does the chmod command do in Linux?"),
    ("how to study for exams", "How do I prepare for exams?"),
    ("monolith vs microservices", "What is the difference between a monolithic and a microservices architecture?"),
    ("what is a trasformer", "What is a transformer?"),
    ("what is pythno", "What is Python?"),
    ("what is dockr", "What is Docker?"),
    ("what is kuberentes", "What is Kubernetes?"),
    ("what is semisupervised learning", "What is semi-supervised learning?"),
    ("what is kmeans clustering", "What is k-means clustering?"),
    ("what is finetuning", "What is fine-tuning?"),
    ("what is crossvalidation", "What is cross-validation?"),
    ("hello world code in python", "How do you write the Hello World code in Python?"),
    ("hello world in python", "How do you write the Hello World code in Python?"),
    ("how to print hello world in python", "How do you write the Hello World code in Python?"),
    ("write python code for hello world", "How do you write the Hello World code in Python?"),
    ("show me python code to print hello world", "How do you write the Hello World code in Python?"),
    ("can you write a python program for hello world", "How do you write the Hello World code in Python?"),
])
def test_knowledge_matches(kb, prompt, expected_question):
    m = kb.find(prompt)
    assert m is not None and m.question == expected_question


@pytest.mark.parametrize("prompt", [
    "", "   ", "!!!???", "\U0001F600\U0001F600", "a" * 5000,
    "what is the capital of narnia",      # unknown word must not match "capital of India"
    "what is a widget in python",         # must not match "What is Python?"
    "how do I cook pasta",
    "I am not happy, thanks for nothing",
    "what is quantum gravity",
])
def test_knowledge_rejects_weak_matches(kb, prompt):
    assert kb.find(prompt) is None


def test_corpus_quality():
    import re
    import string
    from src.knowledge import normalize_query
    printable_ascii = set(string.printable)
    seen = {}

    def count_sentences(text: str) -> int:
        # Only prose counts: code in ``` fences or `backticks` is full of . ! ? that are not sentence ends.
        t = re.sub(r"```.*?```", " CODE ", text)
        t = re.sub(r"`[^`]*`", "CODE", t)
        t = re.sub(r"\b([A-Z]\.\s*)+", "INITIAL ", t)
        t = re.sub(r"\d+\.\d+", "NUM", t)
        t = re.sub(r"([a-zA-Z0-9])!", r"\1_fact", t)
        t = re.sub(r"\b(e\.g\.|i\.e\.|vs\.|etc\.)", "ABBR", t, flags=re.I)
        t = re.sub(r"\.[a-zA-Z0-9]+", "EXT", t)
        sentences = [s.strip() for s in re.split(r"[.!?]+", t) if s.strip()]
        return len(sentences)

    for p in sorted(CORPUS.rglob("*.txt"), key=lambda x: x.as_posix()):
        lines = p.read_text(encoding="utf-8").splitlines()
        for ln, line in enumerate(lines, 1):
            for ch in line:
                assert ch in printable_ascii, f"{p.name}:{ln} non-printable char {ch!r}"
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                assert stripped.startswith("Human: ") or stripped.startswith("Tiny Brain: "), (
                    f"{p.name}:{ln} invalid line format: {stripped[:30]}"
                )

        pairs = []
        for i in range(len(lines)):
            s = lines[i].strip()
            if s.startswith("Human: "):
                assert i + 1 < len(lines) and lines[i + 1].strip().startswith("Tiny Brain: "), (
                    f"{p.name}:{i + 1} Human line without following Tiny Brain line"
                )
                q = s[len("Human: "):].strip()
                a = lines[i + 1].strip()[len("Tiny Brain: "):].strip()
                pairs.append((q, a, i + 1))

        for q, a, ln in pairs:
            norm_q = normalize_query(q)
            assert norm_q not in seen, f"{p.name}:{ln} duplicate question: {q!r} (first in {seen[norm_q]})"
            seen[norm_q] = p.name

            for vendor in ["openai", "anthropic", "chatgpt", "gemini", "claude"]:
                assert vendor not in a.lower(), f"{p.name}:{ln} mentions vendor {vendor}: {a[:40]}"

            sc = count_sentences(a)
            assert 1 <= sc <= 3, f"{p.name}:{ln} sentence count {sc} not in [1, 3]: {a[:60]}"


def test_placeholders_are_filled(tmp_path):
    sub = tmp_path / "branch"
    sub.mkdir()
    (sub / "test.txt").write_text("Human: test size\nTiny Brain: Configured with {params} items.\n", encoding="utf-8")
    local_kb = KnowledgeBase.from_directory(tmp_path, facts={"params": "1,000"})
    assert "1,000" in local_kb.find("test size").answer


def test_identity_does_not_leak_internal_details(kb):
    for q in ["what is tiny brain", "how were you made", "what contents made you", "how do i train you"]:
        ans = kb.find(q).answer.lower()
        for forbidden in ["pytorch", "data/corpus", "checkpoints", "uvicorn", "src.train"]:
            assert forbidden not in ans, f"{q!r} leaked {forbidden!r}"


def test_suggestions_for_near_misses(kb):
    assert "What is gravity?" in kb.suggest("what is quantum gravity")


# ---------------------------------------------------------------- API
needs_model = pytest.mark.skipif(not CHECKPOINT.exists(), reason="no trained checkpoint")


class MockResponse:
    def __init__(self, status_code, body=None, text=""):
        self.status_code = status_code
        self._body = body or {}
        self._text = text
    def json(self):
        return self._body
    @property
    def text(self):
        return self._text or json.dumps(self._body)


class MockStreamResponse:
    def __init__(self, generator):
        self.status_code = 200
        self._gen = generator
    def __enter__(self):
        return self
    def __exit__(self, *args):
        pass
    def iter_text(self):
        return iter(self._gen)


class DirectClient:
    def get(self, path):
        import deploy.app as app_module
        if path == "/health":
            return MockResponse(200, app_module.health_check())
        if path == "/":
            idx = ROOT / "web" / "index.html"
            return MockResponse(200, {}, text=idx.read_text(encoding="utf-8"))
        raise NotImplementedError(path)

    def post(self, path, json=None):
        import deploy.app as app_module
        from pydantic import ValidationError
        if path == "/generate":
            try:
                req = app_module.GenerateRequest(**(json or {}))
                res = app_module.generate_text(req, request=None)
                return MockResponse(200, res.model_dump())
            except ValidationError as e:
                return MockResponse(422, {"detail": str(e)})
            except Exception as e:
                return MockResponse(500, {"detail": str(e)})
        raise NotImplementedError(path)

    def stream(self, method, path, json=None):
        import json as json_lib
        import deploy.app as app_module
        from src.inference import Answer
        if path == "/stream":
            req = app_module.GenerateRequest(**(json or {}))
            chunks = []
            for item in app_module.engine.stream(req.prompt, req.max_tokens, req.temperature, req.top_k,
                                                  req.use_knowledge, req.allow_generated):
                if isinstance(item, Answer):
                    final = app_module._response(req, item, app_module.engine).model_dump()
                    chunks.append(f"data: {json_lib.dumps({'done': True, **final})}\n\n")
                else:
                    chunks.append(f"data: {json_lib.dumps({'text': item})}\n\n")
            return MockStreamResponse(chunks)
        raise NotImplementedError(path)


@pytest.fixture(scope="module")
def client():
    os.environ["RATE_LIMIT_PER_MINUTE"] = "0"
    import deploy.app as app_module
    app_module.RATE_LIMIT = 0
    if app_module.engine is None:
        app_module.engine = app_module.Engine()
    yield DirectClient()


@needs_model
def test_health(client):
    r = client.get("/health").json()
    assert r["model_loaded"] and r["knowledge_entries"] >= 300 and r["status"] == "online"


@needs_model
def test_knowledge_answer(client):
    r = client.post("/generate", json={"prompt": "hi"}).json()
    assert r["source"] == "knowledge" and r["tokens_generated"] == 0 and r["completion"].startswith("Hello")


@needs_model
def test_unknown_question_gets_fallback_with_suggestions_by_default(client):
    r = client.post("/generate", json={"prompt": "tell me about quantum gravity please"}).json()
    assert r["source"] == "fallback" and "What is gravity?" in r["suggestions"]


@needs_model
def test_model_answer_is_clean(client):
    body = {"prompt": "Tell me about quantum gravity please", "max_tokens": 20, "allow_generated": True}
    r = client.post("/generate", json=body).json()
    assert r["source"] == "model"
    assert "\n" not in r["completion"] and "Human:" not in r["completion"]
    assert 1 <= r["tokens_generated"] <= 20


@needs_model
def test_oov_prompt_does_not_corrupt_answer(client):
    # Regression: unknown characters used to shift the prompt/answer boundary.
    r = client.post("/generate", json={"prompt": "\U0001F600\U0001F600 xyzzy plover?", "max_tokens": 10, "use_knowledge": False}).json()
    assert not r["completion"].startswith(("?", "\n", ":")) and "Tiny Brain:" not in r["completion"]


@needs_model
def test_max_tokens_is_honoured(client):
    r = client.post("/generate", json={"prompt": "xyzzy", "max_tokens": 5, "use_knowledge": False}).json()
    assert r["tokens_generated"] <= 5


@needs_model
@pytest.mark.parametrize("body", [
    {}, {"prompt": None}, {"prompt": 123}, {"prompt": ""}, {"prompt": "   "}, {"prompt": "x" * 1001},
    {"prompt": "hi", "max_tokens": 0}, {"prompt": "hi", "max_tokens": 401}, {"prompt": "hi", "max_tokens": 1.5},
    {"prompt": "hi", "temperature": -0.1}, {"prompt": "hi", "temperature": 2.01}, {"prompt": "hi", "temperature": "hot"},
    {"prompt": "hi", "top_k": 0}, {"prompt": "hi", "top_k": 101}, {"prompt": "hi", "admin": True},
])
def test_invalid_requests_rejected(client, body):
    assert client.post("/generate", json=body).status_code == 422


@needs_model
@pytest.mark.parametrize("extra", [
    {"max_tokens": 1}, {"max_tokens": 400}, {"temperature": 2.0, "top_k": 100}, {"temperature": 0.7, "top_k": 1},
    {"top_k": None}, {"prompt": "x" * 1000},
])
def test_boundary_values_accepted(client, extra):
    body = {"prompt": "xyzzy", "use_knowledge": False, **extra}
    assert client.post("/generate", json=body).status_code == 200


@needs_model
def test_stream_endpoint(client):
    with client.stream("POST", "/stream", json={"prompt": "what is ai"}) as r:
        body = "".join(r.iter_text())
    assert r.status_code == 200 and '"done": true' in body and '"source": "knowledge"' in body


@needs_model
def test_web_ui_served(client):
    assert "<html" in client.get("/").text.lower()


def test_rate_limit(monkeypatch):
    from fastapi import HTTPException
    from starlette.requests import Request
    import deploy.app as app_module
    monkeypatch.setattr(app_module, "RATE_LIMIT", 3)
    app_module._hits.clear()
    req = Request({"type": "http", "headers": [], "client": ("1.2.3.4", 1)})
    for _ in range(3):
        app_module.check_rate_limit(req)
    with pytest.raises(HTTPException) as e:
        app_module.check_rate_limit(req)
    assert e.value.status_code == 429


def test_engine_without_model_still_answers_from_knowledge(tmp_path):
    e = Engine(checkpoint_path=tmp_path / "missing.pt", corpus_dir=CORPUS)
    assert not e.model_loaded and e.load_error
    assert e.answer("what is python").source == "knowledge"
    assert e.answer("xyzzy plover").source == "fallback"


def test_server_finds_files_from_any_working_directory(tmp_path):
    code = "from src.inference import Engine; import sys; sys.exit(0 if Engine().knowledge.pairs else 1)"
    r = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, env={**os.environ, "PYTHONPATH": str(ROOT)})
    assert r.returncode == 0


# ---------------------------------------------------------------- training CLI
def test_train_rejects_bad_arguments():
    for args in (["--d_model", "30", "--n_head", "4"], ["--max_steps", "0"], ["--data", "nope"]):
        r = subprocess.run([sys.executable, "-m", "src.train", *args], cwd=ROOT, capture_output=True, text=True)
        assert r.returncode == 2 and "error" in r.stderr


def test_train_smoke(tmp_path):
    r = subprocess.run(
        [sys.executable, "-m", "src.train", "--max_steps", "4", "--eval_interval", "2", "--eval_batches", "1",
         "--batch_size", "2", "--block_size", "32", "--d_model", "16", "--n_head", "2", "--n_layer", "1",
         "--checkpoint_dir", str(tmp_path), "--vocab_path", str(tmp_path / "v.json")],
        cwd=ROOT, capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert r.returncode == 0, r.stderr
    ckpt = torch.load(tmp_path / "best_model.pt", map_location="cpu")
    assert "optimizer_state_dict" not in ckpt and "vocab" in ckpt
