"""PDF RAG: ask questions over your documents, locally.

Local chunking plus keyword retrieval, answered by Ollama. No paid
vector database and no paid API key are needed. PDF text extraction here
is intentionally simple (plain text in PDF content streams); for best
results use text-based PDFs or paste text directly.

Run: streamlit run app.py (from this folder)
"""

import os
import re
import sys

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
)

from xylos_llm.client import OllamaClient, get_model

DEFAULT_MODEL = "llama3.2"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split text into overlapping chunks (pure function)."""
    text = " ".join(text.split())
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start : start + chunk_size])
        if start + chunk_size >= len(text):
            break
        start += chunk_size - overlap
    return chunks


def _words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def retrieve(chunks, query, top_k=3):
    """Rank chunks by shared words with the query (pure function)."""
    query_words = set(_words(query))
    if not query_words:
        return []
    scored = []
    for chunk in chunks:
        chunk_words = set(_words(chunk))
        score = len(query_words & chunk_words)
        if score > 0:
            scored.append((score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in scored[:top_k]]


def build_prompt(chunks, question):
    """Build the grounded answer prompt (pure function)."""
    context = "\n\n".join(chunks)
    return (
        "Answer the question using only the context below. "
        "If the answer is not in the context, say so.\n\n"
        "Context:\n" + context + "\n\nQuestion: " + question + "\nAnswer:"
    )


def extract_text_from_pdf_bytes(data):
    """Best-effort text extraction from simple text-based PDFs.

    Pulls text shown with the Tj operator. This covers many PDFs made
    by common tools; scanned or heavily encoded PDFs may return little
    or no text, in which case pasting text works instead.
    """
    parts = []
    for match in re.finditer(rb"\((?:[^()\\]|\\.)*\)\s*Tj", data):
        raw = match.group(0)
        inner = raw[1 : raw.rfind(b")")]
        text = inner.decode("latin-1")
        text = text.replace("\\(", "(").replace("\\)", ")").replace("\\\\", "\\")
        parts.append(text)
    return " ".join(parts)


def smoke_check():
    """Runs without an Ollama server; checks chunking and retrieval."""
    text = "Cats are small animals. " * 40 + "Dogs are loyal animals. " * 40
    chunks = chunk_text(text)
    assert len(chunks) > 1
    assert all(len(c) <= CHUNK_SIZE for c in chunks)
    top = retrieve(chunks, "tell me about dogs")
    assert top, "retrieval should find the dog chunk"
    assert "Dogs" in top[0]
    prompt = build_prompt(top, "What are dogs like?")
    assert "Dogs" in prompt and "What are dogs like?" in prompt
    assert extract_text_from_pdf_bytes(b"(hello) Tj") == "hello"
    assert get_model()
    return True


def main():
    import streamlit as st

    st.set_page_config(page_title="PDF RAG")
    st.title("PDF RAG (local)")

    client = OllamaClient()
    if not client.is_available():
        st.warning(
            "Ollama is not running. Start it with `ollama serve` and pull a "
            "model with `ollama pull llama3.2`."
        )

    uploaded = st.file_uploader("Upload a PDF or text file", type=["pdf", "txt"])
    pasted = st.text_area("Or paste text here", height=150)
    question = st.text_input("Ask a question about the document")

    text = ""
    if uploaded is not None:
        data = uploaded.read()
        if uploaded.name.lower().endswith(".pdf"):
            text = extract_text_from_pdf_bytes(data)
        else:
            text = data.decode("utf-8", errors="ignore")
    if pasted.strip():
        text = (text + "\n" + pasted) if text else pasted

    if st.button("Ask") and question.strip():
        if not text.strip():
            st.error("Add a document or paste some text first.")
        else:
            chunks = chunk_text(text)
            top = retrieve(chunks, question)
            if not top:
                st.info("No relevant passage found in the document.")
            else:
                with st.spinner("Answering..."):
                    try:
                        answer = client.chat(
                            get_model(),
                            [
                                {
                                    "role": "user",
                                    "content": build_prompt(top, question),
                                }
                            ],
                        )
                    except Exception as exc:
                        answer = "Could not reach Ollama: " + str(exc)
                st.markdown(answer)
                with st.expander("Retrieved passages"):
                    for chunk in top:
                        st.markdown(chunk)


if __name__ == "__main__":
    main()
