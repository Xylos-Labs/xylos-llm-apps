"""Smoke test for code-reviewer. Runs without an Ollama server."""

import importlib.util
import os

APP_PATH = os.path.join(os.path.dirname(__file__), "app.py")

spec = importlib.util.spec_from_file_location("app_code_reviewer", APP_PATH)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def test_smoke_check():
    assert app.smoke_check() is True


def test_parse_findings_no_headings():
    assert app.parse_findings("- stray bullet\n- another") == {}


def test_parse_findings_empty():
    assert app.parse_findings("") == {}
