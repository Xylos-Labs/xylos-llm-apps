"""Smoke test for pdf-rag. Runs without an Ollama server."""

import importlib.util
import os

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
