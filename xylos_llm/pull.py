"""Helpers for pulling Ollama models."""

import subprocess


def model_is_installed(model, models):
    """Return True when model appears in installed model names."""
    if not model:
        return False
    names = set(models or [])
    if model in names:
        return True
    if ":" in model:
        return model.split(":", 1)[0] in names
    return f"{model}:latest" in names


def pull_model(model, runner=None):
    """Pull an Ollama model and return (ok, message).

    `runner` defaults to subprocess.run and must accept the same arguments.
    """
    if not model or not str(model).strip():
        return False, "model name is required"
    model = str(model).strip()
    if runner is None:
        runner = subprocess.run
    cmd = ["ollama", "pull", model]
    try:
        result = runner(cmd, capture_output=True, text=True)
    except Exception as exc:
        return False, str(exc)

    returncode = getattr(result, "returncode", 1)
    stdout = (getattr(result, "stdout", "") or "").strip()
    stderr = (getattr(result, "stderr", "") or "").strip()
    if returncode == 0:
        message = stdout or stderr or f"Pulled {model}."
        return True, message
    message = stderr or stdout or f"ollama pull failed with exit code {returncode}"
    return False, message
