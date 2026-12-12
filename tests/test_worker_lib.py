# Runs the Node unit tests for worker_lib.js / worker.js (entity extraction, Wikipedia cache,
# country scoping, fact guardrails, bucket chain continuity and the list post-processor).
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")


@needs_node
def test_worker_js_syntax():
    r = subprocess.run(["node", "--check", str(ROOT / "worker.js")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


@needs_node
def test_worker_lib_node_suite():
    r = subprocess.run(["node", "--test", "tests/worker_lib.test.mjs", "tests/search_routers.test.mjs"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=ROOT, timeout=120)
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert re.search(r"\bfail 0\b", out), out
