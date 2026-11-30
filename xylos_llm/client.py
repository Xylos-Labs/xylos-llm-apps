"""Minimal Ollama HTTP client using only the Python standard library.

No paid API key is needed. The client talks to a local Ollama server
(default http://localhost:11434) and every function that needs the server
fails cleanly when it is not running, so smoke tests never need a model.
"""

import json
import os
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL = "llama3.2"


def get_base_url():
    """Ollama server URL, overridable with OLLAMA_BASE_URL."""
    return os.environ.get("OLLAMA_BASE_URL", DEFAULT_BASE_URL)


def get_model():
    """Default model name, overridable with OLLAMA_MODEL."""
    return os.environ.get("OLLAMA_MODEL", DEFAULT_MODEL)


def build_chat_payload(model, messages, options=None):
    """Build the JSON payload for POST /api/chat (pure function)."""
    payload = {"model": model, "messages": messages, "stream": False}
    if options:
        payload["options"] = options
    return payload


class OllamaClient:
    """Tiny wrapper around the Ollama HTTP API."""

    def __init__(self, base_url=None, timeout=120):
        self.base_url = (base_url or get_base_url()).rstrip("/")
        self.timeout = timeout

    def _post(self, path, payload):
        req = urllib.request.Request(
            self.base_url + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def is_available(self):
        """True when the Ollama server answers, False otherwise."""
        try:
            with urllib.request.urlopen(
                self.base_url + "/api/tags", timeout=5
            ) as resp:
                return resp.status == 200
        except Exception:
            return False

    def list_models(self):
        """Names of models installed locally, or [] when unavailable."""
        try:
            with urllib.request.urlopen(
                self.base_url + "/api/tags", timeout=10
            ) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return [m.get("name", "") for m in data.get("models", [])]
        except Exception:
            return []

    def chat(self, model, messages, options=None):
        """One non-streaming chat completion; returns the reply text."""
        data = self._post("/api/chat", build_chat_payload(model, messages, options))
        return data.get("message", {}).get("content", "")


def smoke_check():
    """Pure-logic check that runs without an Ollama server."""
    payload = build_chat_payload(
        "llama3.2", [{"role": "user", "content": "hi"}]
    )
    assert payload["model"] == "llama3.2"
    assert payload["messages"][0]["content"] == "hi"
    assert payload["stream"] is False
    assert get_model(), "default model must be a non-empty string"
    assert get_base_url().startswith("http"), "base URL must be HTTP"
    return True
