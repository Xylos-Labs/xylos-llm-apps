"""Tests for the Ollama model pull helper (no Ollama server needed)."""

from xylos_llm.pull import pull_model


class FakeResult:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


def test_pull_model_success():
    calls = {}

    def runner(cmd, capture_output, text):
        calls["cmd"] = cmd
        calls["capture_output"] = capture_output
        calls["text"] = text
        return FakeResult(returncode=0, stdout="pulled")

    ok, message = pull_model("llama3.2", runner=runner)
    assert ok is True
    assert message == "pulled"
    assert calls["cmd"] == ["ollama", "pull", "llama3.2"]
    assert calls["capture_output"] is True
    assert calls["text"] is True


def test_pull_model_failure_reports_error():
    def runner(cmd, capture_output, text):
        return FakeResult(returncode=1, stderr="model not found")

    ok, message = pull_model("missing:model", runner=runner)
    assert ok is False
    assert message == "model not found"


def test_pull_model_exception():
    def runner(cmd, capture_output, text):
        raise FileNotFoundError("ollama not installed")

    ok, message = pull_model("llama3.2", runner=runner)
    assert ok is False
    assert "ollama not installed" in message


def test_pull_model_requires_name():
    ok, message = pull_model("  ")
    assert ok is False
    assert "required" in message
