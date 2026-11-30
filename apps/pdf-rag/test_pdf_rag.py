"""Smoke test for pdf-rag. Runs without an Ollama server."""

import importlib.util
import os

from streamlit.testing.v1 import AppTest

APP_PATH = os.path.join(os.path.dirname(__file__), "app.py")

spec = importlib.util.spec_from_file_location("app_pdf_rag", APP_PATH)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def test_smoke_check():
    assert app.smoke_check() is True


def test_chunk_text_empty():
    assert app.chunk_text("") == []


def test_chunk_text_overlap():
    chunks = app.chunk_text("word " * 200, chunk_size=50, overlap=10)
    assert len(chunks) > 1
    assert all(len(c) <= 50 for c in chunks)


def test_retrieve_no_match():
    chunks = ["cats are cute", "dogs are loyal"]
    assert app.retrieve(chunks, "quantum physics") == []


def test_extract_pdf_bytes():
    assert app.extract_text_from_pdf_bytes(b"(hello world) Tj") == "hello world"
    assert app.extract_text_from_pdf_bytes(b"no text here") == ""


def test_answer_shows_the_exact_retrieved_passages(monkeypatch):
    from xylos_llm.client import OllamaClient

    prompts = []
    monkeypatch.setattr(OllamaClient, "is_available", lambda self: True)

    def chat(self, model, messages):
        prompts.append(messages[0]["content"])
        return "Refunds take 14 days."

    monkeypatch.setattr(OllamaClient, "chat", chat)
    app_test = AppTest.from_file(APP_PATH).run()
    text = "Refunds take 14 days. Keep your receipt."
    question = "How long do refunds take?"
    app_test.text_area[0].input(text)
    app_test.text_input[0].input(question)
    app_test.button[0].click().run()

    assert not app_test.exception
    passages = app.retrieve(app.chunk_text(text), question)
    assert passages
    assert prompts == [app.build_prompt(passages, question)]
    assert [item.value for item in app_test.expander[0].markdown] == passages
