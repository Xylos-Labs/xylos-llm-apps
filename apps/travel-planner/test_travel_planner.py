"""Smoke test for travel-planner. Runs without an Ollama server."""

import importlib.util
import os

APP_PATH = os.path.join(os.path.dirname(__file__), "app.py")

spec = importlib.util.spec_from_file_location("app_travel_planner", APP_PATH)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def test_smoke_check():
    assert app.smoke_check() is True


def test_build_prompt_no_interests():
    prompt = app.build_prompt("Kandy", 2, [], "budget")
    assert "Kandy" in prompt and "general sightseeing" in prompt


def test_parse_days_no_days():
    assert app.parse_days("Just some text, no day headings.") == []
