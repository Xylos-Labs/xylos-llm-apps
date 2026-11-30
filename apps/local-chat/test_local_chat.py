"""Smoke test for local-chat. Runs without an Ollama server."""

import importlib.util
import os

APP_PATH = os.path.join(os.path.dirname(__file__), "app.py")

spec = importlib.util.spec_from_file_location("app_local_chat", APP_PATH)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def test_smoke_check():
    assert app.smoke_check() is True


def test_build_messages_keeps_order():
    history = [
        {"role": "user", "content": "a"},
        {"role": "assistant", "content": "b"},
    ]
    msgs = app.build_messages(history, "c")
    assert [m["content"] for m in msgs] == ["a", "b", "c"]


def test_build_messages_empty_history():
    assert app.build_messages([], "hello") == [
        {"role": "user", "content": "hello"}
    ]
