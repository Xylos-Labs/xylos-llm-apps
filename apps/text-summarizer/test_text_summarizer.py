"""Smoke test for text-summarizer. Runs without an Ollama server."""

import importlib.util
import os

import pytest

APP_PATH = os.path.join(os.path.dirname(__file__), "app.py")

spec = importlib.util.spec_from_file_location("app_text_summarizer", APP_PATH)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def test_smoke_check():
    assert app.smoke_check() is True


def test_truncate_short_text_unchanged():
    assert app.truncate_text("hello") == "hello"


def test_build_prompt_bad_mode():
    with pytest.raises(ValueError):
        app.build_prompt("some text", "essay")
