# Runs the Node unit tests for worker_lib.js / worker.js (entity extraction, Wikipedia cache,
# country scoping, fact guardrails, prompt efficiency and the list post-processor).
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_worker_js_syntax():
    r = subprocess.run(["node", "--check", str(ROOT / "worker.js")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_worker_lib_node_suite():
    r = subprocess.run(["node", str(ROOT / "tests" / "worker_lib.test.mjs")], capture_output=True, text=True,
                       cwd=ROOT, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "worker_lib tests passed" in r.stdout
