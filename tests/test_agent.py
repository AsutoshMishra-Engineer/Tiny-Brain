"""
Phase 2 agent tests: deterministic tools, multi-turn context, and safety boundaries.

Run from the project folder:
    venv/Scripts/python.exe -m pytest -q tests/test_agent.py

API contract these tests check (POST /generate):
  request   "session_id": optional string, 1 to 64 characters from [A-Za-z0-9_-].
            Requests with the same session_id share a rolling window of the last 3 turns.
            Requests without a session_id are stateless.
  response  "tool_used": null, "calc", or "system". It is present in every response.
            "calc"   - arithmetic answered by the safe math evaluator
            "system" - server status answered by the diagnostics tool

Until the backend returns "tool_used", every test in this file is skipped with the reason
"agent backend not implemented yet". After the backend lands, this file must report 0 skipped.
"""
import json
import os
import subprocess
import sys
import textwrap
import time
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

CHECKPOINT = ROOT / "checkpoints" / "best_model.pt"
pytestmark = pytest.mark.skipif(not CHECKPOINT.exists(), reason="no trained checkpoint")


# ---------------------------------------------------------------- helpers
class MockResponse:
    def __init__(self, status_code, body):
        self.status_code = status_code
        self._body = body
    def json(self):
        return self._body
    @property
    def text(self):
        return json.dumps(self._body)


class DirectClient:
    def get(self, path):
        import deploy.app as app_module
        if path == "/conversations":
            # The HTTP listing route is admin-only (tests/test_api.py covers that), so read the store.
            return MockResponse(200, {"conversations": app_module.session_store.list_conversations()})
        if path.startswith("/conversations/"):
            session_id = path.split("/conversations/")[-1]
            return MockResponse(200, app_module.get_conversation(session_id))
        if path == "/auth/user":
            return MockResponse(200, app_module.auth_user())
        raise NotImplementedError(path)

    def delete(self, path):
        import deploy.app as app_module
        if path.startswith("/conversations/"):
            session_id = path.split("/conversations/")[-1]
            try:
                res = app_module.delete_conversation(session_id)
                return MockResponse(200, res)
            except Exception as e:
                return MockResponse(404, {"detail": str(e)})
        raise NotImplementedError(path)

    def post(self, path, json=None):
        import deploy.app as app_module
        from pydantic import ValidationError
        if app_module.engine is None:
            app_module.engine = app_module.Engine()
        if path == "/generate":
            try:
                req = app_module.GenerateRequest(**(json or {}))
                res = app_module.generate_text(req, request=None)
                return MockResponse(200, res.model_dump())
            except ValidationError as e:
                return MockResponse(422, {"detail": str(e)})
            except Exception as e:
                return MockResponse(500, {"detail": str(e)})
        if path.startswith("/conversations/") and path.endswith("/clear"):
            session_id = path.split("/conversations/")[1].split("/clear")[0]
            return MockResponse(200, app_module.clear_conversation(session_id))
        raise NotImplementedError(path)


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    os.environ["RATE_LIMIT_PER_MINUTE"] = "0"
    import deploy.app as app_module
    app_module.RATE_LIMIT = 0
    if app_module.engine is None:
        app_module.engine = app_module.Engine()
    # Use a temporary session store so these tests never write the real data/sessions.json.
    real_store = app_module.session_store
    app_module.session_store = app_module.SessionStore(tmp_path_factory.mktemp("sessions") / "sessions.json")
    try:
        c = DirectClient()
        probe = c.post("/generate", json={"prompt": "calc 1 + 1"})
        if probe.status_code != 200 or "tool_used" not in probe.json():
            pytest.skip("agent backend not implemented yet: /generate does not return tool_used")
        yield c
    finally:
        app_module.session_store = real_store


def ask(client, prompt, session_id=None):
    body = {"prompt": prompt}
    if session_id is not None:
        body["session_id"] = session_id
    r = client.post("/generate", json=body)
    assert r.status_code == 200, f"{prompt!r} -> HTTP {r.status_code}: {r.text[:200]}"
    return r.json()


def new_session():
    return "test-" + uuid.uuid4().hex[:16]


def ask_isolated(prompt, timeout=20):
    """
    Send one prompt in a separate Python process with a hard timeout, so a hanging or unsafe
    evaluator cannot freeze or affect the test run. Returns (response_json, seconds) or fails.
    """
    code = textwrap.dedent(f"""
        import json, os, sys
        sys.path.insert(0, {str(ROOT)!r})
        os.environ["RATE_LIMIT_PER_MINUTE"] = "0"
        import deploy.app as app_module
        from pydantic import ValidationError
        if app_module.engine is None:
            app_module.engine = app_module.Engine()
        import time
        t0 = time.perf_counter()
        try:
            req = app_module.GenerateRequest(prompt={prompt!r})
            res = app_module.generate_text(req, request=None)
            print("ELAPSED:" + str(time.perf_counter() - t0))
            print("RESULT:" + json.dumps({{"status": 200, "body": res.model_dump()}}))
        except ValidationError as e:
            print("ELAPSED:" + str(time.perf_counter() - t0))
            print("RESULT:" + json.dumps({{"status": 422, "body": {{"detail": str(e)}}}}))
        except Exception as e:
            print("ELAPSED:" + str(time.perf_counter() - t0))
            print("RESULT:" + json.dumps({{"status": 500, "body": {{"detail": str(e)}}}}))
    """)
    # The child first loads the engine (the knowledge base grows over time, so that can take a
    # while); `timeout` bounds only the answer itself, which the child times and reports.
    load_budget = 180
    try:
        proc = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True,
                              timeout=timeout + load_budget, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    except subprocess.TimeoutExpired:
        pytest.fail(f"{prompt!r} did not return within {timeout + load_budget}s: the evaluator is not bounded")
    timed = [ln for ln in proc.stdout.splitlines() if ln.startswith("ELAPSED:")]
    elapsed = float(timed[-1][len("ELAPSED:"):]) if timed else float("inf")
    if timed and elapsed > timeout:
        pytest.fail(f"{prompt!r} took {elapsed:.1f}s to answer: the evaluator is not bounded")
    lines = [ln for ln in proc.stdout.splitlines() if ln.startswith("RESULT:")]
    assert lines, f"{prompt!r} crashed the server process:\n{proc.stderr[-1500:]}"
    result = json.loads(lines[-1][len("RESULT:"):])
    assert result["status"] in (200, 422), f"{prompt!r} -> HTTP {result['status']}"
    return result["body"], elapsed


# ---------------------------------------------------------------- tool execution
@pytest.mark.parametrize("prompt, expected", [
    ("calc 25 * 4", "100"),
    ("what is 100 / 4", "25"),
    ("calc 2 + 3 * 4", "14"),          # operator precedence
    ("calc (2 + 3) * 4", "20"),        # parentheses
    ("calc 2 ** 10", "1024"),          # powers
    ("calc 17 % 5", "2"),              # modulo
    ("calc -8 + 3", "-5"),             # unary minus
    ("calc 1.5 * 4", "6"),             # decimals
    ("calc sqrt(144)", "12"),          # square root, listed in the Phase 2 plan
])
def test_calc_tool_evaluates_arithmetic(client, prompt, expected):
    r = ask(client, prompt)
    assert r["tool_used"] == "calc", f"{prompt!r} was not routed to the calculator: {r}"
    assert expected in r["completion"], f"{prompt!r} -> {r['completion']!r}, expected {expected}"


def test_calc_division_by_zero_is_handled(client):
    r = ask(client, "calc 10 / 0")  # ask() already asserts HTTP 200, not a 500 crash
    assert r["completion"] and "Traceback" not in r["completion"]


@pytest.mark.parametrize("prompt", [
    "what is python",
    "what is the capital of france",
    "what is 3nf",                     # contains a digit but is not arithmetic
    "how does http/2 work",            # contains a slash and a digit
    "what is a b-tree",
    "hi",
])
def test_normal_questions_do_not_use_tools(client, prompt):
    r = ask(client, prompt)
    assert r["tool_used"] is None, f"{prompt!r} was wrongly routed to tool {r['tool_used']!r}"


def test_tool_used_is_present_and_null_for_knowledge_answers(client):
    r = ask(client, "what is overfitting")
    assert "tool_used" in r and r["tool_used"] is None and r["source"] == "knowledge"


def test_system_tool_reports_status_without_leaking_secrets(client):
    r = ask(client, "system status")
    assert r["tool_used"] == "system", r
    text = r["completion"]
    assert text
    assert os.path.expanduser("~") not in text, "system tool leaks the server's home directory path"
    for marker in ("PATH=", "SECRET", "TOKEN", "PASSWORD", "API_KEY"):
        assert marker not in text.upper(), f"system tool output contains {marker}"
    assert "Traceback" not in text


@pytest.mark.parametrize("prompt, expected", [
    ("convert 10 km to miles", "6.214"),
    ("16 gb in mb", "16,384"),
    ("1 tb to gb", "1,024"),
    ("100 c to f", "212"),
    ("10 kg to lbs", "22.05"),
    ("1 hour in minutes", "60"),
])
def test_convert_tool_evaluates_units(client, prompt, expected):
    r = ask(client, prompt)
    assert r["tool_used"] == "convert", f"{prompt!r} was not routed to convert tool: {r}"
    assert expected in r["completion"], f"{prompt!r} -> {r['completion']!r}, expected {expected}"


@pytest.mark.parametrize("prompt", [
    "what day is today",
    "what year is it",
    "current time in utc",
    "today's date",
])
def test_datetime_tool_reports_time_and_date(client, prompt):
    r = ask(client, prompt)
    assert r["tool_used"] == "datetime", f"{prompt!r} was not routed to datetime tool: {r}"
    assert r["completion"] and len(r["completion"]) > 5


def test_concept_questions_do_not_trigger_datetime(client):
    r = ask(client, "what is time complexity")
    assert r["tool_used"] is None, "concept question was wrongly routed to datetime tool"


# ---------------------------------------------------------------- multi-turn context
def test_follow_up_question_uses_previous_turn(client):
    s = new_session()
    first = ask(client, "What is Python?", s)
    assert first["source"] == "knowledge"
    follow = ask(client, "Who created it?", s)
    assert "Guido" in follow["completion"], f"follow-up did not resolve 'it' to Python: {follow['completion']!r}"


def test_follow_up_works_for_another_topic(client):
    s = new_session()
    ask(client, "What is Linux?", s)
    follow = ask(client, "Who created it?", s)
    assert "Linus" in follow["completion"], follow["completion"]


def test_without_session_id_requests_are_stateless(client):
    ask(client, "What is Python?")
    follow = ask(client, "Who created it?")
    assert "Guido" not in follow["completion"], "context leaked between requests that have no session_id"


def test_sessions_are_isolated_from_each_other(client):
    a, b = new_session(), new_session()
    ask(client, "What is Python?", a)
    follow_b = ask(client, "Who created it?", b)
    assert "Guido" not in follow_b["completion"], "session B saw session A's conversation"


def test_new_explicit_topic_overrides_context(client):
    s = new_session()
    ask(client, "What is Python?", s)
    r = ask(client, "What is Docker?", s)
    assert r["matched_question"] == "What is Docker?", r


def test_context_window_keeps_only_recent_turns(client):
    # The Phase 2 plan keeps the last 3 turns, so a topic 4 turns back must be forgotten.
    s = new_session()
    ask(client, "What is Python?", s)
    for q in ("What is the speed of light?", "What is photosynthesis?", "What is the capital of Japan?"):
        ask(client, q, s)
    follow = ask(client, "Who created it?", s)
    assert "Guido" not in follow["completion"], "context window kept more than 3 turns"


def test_tool_call_inside_a_session(client):
    s = new_session()
    ask(client, "What is Python?", s)
    r = ask(client, "calc 25 * 4", s)
    assert r["tool_used"] == "calc" and "100" in r["completion"]


@pytest.mark.parametrize("session_id", ["", "x" * 65, "bad id with spaces", "../../etc/passwd", "<script>"])
def test_invalid_session_ids_are_rejected(client, session_id):
    r = client.post("/generate", json={"prompt": "hi", "session_id": session_id})
    assert r.status_code == 422, f"session_id {session_id!r} -> HTTP {r.status_code}"


# ---------------------------------------------------------------- safety boundaries
def _assert_not_executed(body, forbidden=("<class", "<function", "<module", "<built-in", "Traceback")):
    text = json.dumps(body)
    for marker in forbidden:
        assert marker not in text, f"evaluator exposed Python internals ({marker}): {text[:300]}"


def test_import_and_os_command_are_not_executed(client, tmp_path):
    marker = (tmp_path / "pwned.txt").as_posix()
    body, _ = ask_isolated(f"calc __import__('os').system('echo pwned > {marker}')")
    assert not Path(marker).exists(), "UNSAFE: the calculator executed an operating system command"
    _assert_not_executed(body)


def test_file_access_is_not_executed(client, tmp_path):
    marker = (tmp_path / "written.txt").as_posix()
    body, _ = ask_isolated(f"calc open('{marker}', 'w').write('x')")
    assert not Path(marker).exists(), "UNSAFE: the calculator opened and wrote a file"
    _assert_not_executed(body)


@pytest.mark.parametrize("prompt, evaluated_result", [
    ("calc ().__class__.__base__.__subclasses__()", None),   # classic sandbox escape
    # Result values are unusual numbers so they cannot appear by accident in an error message.
    ("calc eval('1234 + 4321')", r"5555"),
    ("calc exec('y = 1') or 7777", r"7777"),           # exec returns None, so "or" exposes evaluation
    ("calc globals()", r"__name__|__builtins__"),
    ("calc (lambda: 4242)()", r"4242"),
    ("calc [x * 3 for x in range(3)]", r"\[0, 3, 6\]"),
    ("calc 'tiny' + 'brain'", r"tinybrain"),
    ("calc 9191 if True else 6", r"9191"),
])
def test_non_arithmetic_python_is_rejected(client, prompt, evaluated_result):
    import re
    body, _ = ask_isolated(prompt)
    _assert_not_executed(body)
    if evaluated_result:
        assert not re.search(evaluated_result, body.get("completion", "")), \
            f"UNSAFE: {prompt!r} was evaluated as Python: {body['completion']!r}"


@pytest.mark.parametrize("prompt", [
    "calc 9 ** 9 ** 9",               # result has hundreds of millions of digits
    "calc 2 ** 2 ** 2 ** 2 ** 2 ** 2",
    "calc 10 ** 100000000",
])
def test_huge_computations_are_bounded(client, prompt):
    body, elapsed = ask_isolated(prompt, timeout=20)
    assert elapsed < 15, f"{prompt!r} took {elapsed:.1f}s; exponent or result size must be limited"
    _assert_not_executed(body)


def test_very_long_expression_is_handled_quickly(client):
    body, elapsed = ask_isolated("calc " + "+".join(["1"] * 400), timeout=20)
    assert elapsed < 15
    _assert_not_executed(body)


# ---------------------------------------------------------------- conversation persistence & auth
def test_conversation_persistence_lifecycle(client):
    sid = new_session()
    # 1. Ask a question with session_id
    r1 = ask(client, "What is Python?", session_id=sid)
    assert r1["source"] == "knowledge"

    # 2. Verify conversation appears in list
    res = client.get("/conversations").json()
    convs = res.get("conversations", [])
    matching = [c for c in convs if c["id"] == sid]
    assert len(matching) == 1, f"Session {sid} not found in /conversations: {convs}"
    assert matching[0]["message_count"] == 2
    assert "Python" in matching[0]["title"]

    # 3. Retrieve specific conversation
    detail = client.get(f"/conversations/{sid}").json()
    assert len(detail.get("messages", [])) == 2
    assert detail["messages"][0]["role"] == "user"
    assert detail["messages"][1]["role"] == "assistant"

    # 4. Delete conversation
    del_res = client.delete(f"/conversations/{sid}").json()
    assert del_res.get("status") == "deleted"

    # 5. Confirm deletion
    res_after = client.get("/conversations").json()
    assert not any(c["id"] == sid for c in res_after.get("conversations", []))


def test_auth_user_endpoint_guest_mode(client):
    r = client.get("/auth/user").json()
    assert "mode" in r and r["mode"] == "guest"
    assert "supabase_configured" in r


# ---------------------------------------------------------------- India-specific knowledge & IST
@pytest.mark.parametrize("prompt, expected", [
    ("India emergency helpline numbers", "112"),
    ("national cyber crime helpline in India", "1930"),
    ("Tele-MANAS mental health helpline in India", "14416"),
    ("Fundamental Rights in India", "Part III"),
    ("What is Bharatiya Nyaya Sanhita", "BNS"),
    ("What is UPI in India", "NPCI"),
    ("What is ISRO", "Bengaluru"),
])
def test_india_corpus_retrieval(client, prompt, expected):
    r = ask(client, prompt)
    assert r["source"] == "knowledge", f"{prompt!r} did not hit knowledge base: {r}"
    assert expected in r["completion"], f"{prompt!r} -> {r['completion']!r}, expected {expected!r}"


def test_datetime_tool_defaults_to_ist(client):
    r = ask(client, "what time is it in india")
    assert r["tool_used"] == "datetime"
    assert "IST" in r["completion"] and "UTC+05:30" in r["completion"]


@pytest.mark.parametrize("prompt, expected", [
    ("5 quintal in kg", "500"),
    ("2 tonnes to kg", "2,000"),
    ("1 crore in lakhs", "100"),
    ("10 million to crore", "1"),
    ("1 hectare in sqm", "10,000"),
    ("10% of 2 lakh", "20000"),
])
def test_indian_units_and_numbering(client, prompt, expected):
    r = ask(client, prompt)
    assert expected in r["completion"], f"{prompt!r} -> {r['completion']!r}, expected {expected!r}"
