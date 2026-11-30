"""Text Summarizer: short paragraph or bullet summary, locally.

Runs free with Ollama. No paid API key is needed.
Run: streamlit run app.py (from this folder)
"""

import os
import sys

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
)

from xylos_llm.client import OllamaClient, get_model

DEFAULT_MODEL = "llama3.2"
MAX_CHARS = 8000
MODES = ("short", "bullets")


def truncate_text(text, max_chars=MAX_CHARS):
    """Trim over-long input, keeping the start (pure function)."""
    text = text.strip()
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n[... truncated ...]"


def build_prompt(text, mode):
    """Build the summary prompt (pure function)."""
    if mode not in MODES:
        raise ValueError("mode must be one of: " + ", ".join(MODES))
    if mode == "bullets":
        instruction = (
            "Summarize the text below as 5-8 bullet points, each starting "
            "with '- '. Cover only the key points."
        )
    else:
        instruction = (
            "Summarize the text below in one short paragraph of 3-5 "
            "sentences. Keep only the key points."
        )
    return instruction + "\n\nText:\n" + text + "\n\nSummary:"


def smoke_check():
    """Runs without an Ollama server; checks prompt and truncation."""
    text = "The quick brown fox jumps over the lazy dog. " * 50
    short = build_prompt(truncate_text(text), "short")
    assert "short paragraph" in short
    bullets = build_prompt(truncate_text(text), "bullets")
    assert "bullet points" in bullets
    long_text = "x" * (MAX_CHARS + 100)
    truncated = truncate_text(long_text)
    assert len(truncated) <= MAX_CHARS + len("\n[... truncated ...]")
    assert truncated.endswith("[... truncated ...]")
    try:
        build_prompt(text, "wrong-mode")
    except ValueError:
        pass
    else:
        raise AssertionError("bad mode should raise ValueError")
    assert get_model()
    return True


def main():
    import streamlit as st

    st.set_page_config(page_title="Text Summarizer")
    st.title("Text Summarizer (local)")

    client = OllamaClient()
    if not client.is_available():
        st.warning(
            "Ollama is not running. Start it with `ollama serve` and pull a "
            "model with `ollama pull llama3.2`."
        )

    mode = st.radio("Mode", ["short", "bullets"], horizontal=True)
    text = st.text_area("Paste text to summarize", height=250)

    if st.button("Summarize") and text.strip():
        with st.spinner("Summarizing..."):
            try:
                summary = client.chat(
                    get_model(),
                    [
                        {
                            "role": "user",
                            "content": build_prompt(truncate_text(text), mode),
                        }
                    ],
                )
            except Exception as exc:
                summary = "Could not reach Ollama: " + str(exc)
        st.markdown(summary)


if __name__ == "__main__":
    main()
