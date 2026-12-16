"""Local Chat: chat with a local Ollama model, with history.

Runs free with Ollama. No paid API key is needed.
Run: streamlit run app.py (from this folder)
"""

import os
import sys

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
)

from xylos_llm.client import OllamaClient, get_model
from xylos_llm.pull import model_is_installed, pull_model

DEFAULT_MODEL = "llama3.2"


def build_messages(history, user_text):
    """Conversation history plus the new user message (pure function)."""
    messages = [
        {"role": m["role"], "content": m["content"]} for m in history
    ]
    messages.append({"role": "user", "content": user_text})
    return messages


def smoke_check():
    """Runs without an Ollama server; checks pure message building."""
    msgs = build_messages(
        [
            {"role": "user", "content": "hello"},
            {"role": "assistant", "content": "hi there"},
        ],
        "how are you?",
    )
    assert len(msgs) == 3
    assert msgs[0] == {"role": "user", "content": "hello"}
    assert msgs[-1] == {"role": "user", "content": "how are you?"}
    assert get_model(), "default model must be set"
    return True


def main():
    import streamlit as st

    st.set_page_config(page_title="Local Chat")
    st.title("Local Chat (Ollama)")

    client = OllamaClient()
    models = client.list_models()
    default_model = get_model()
    model = st.selectbox(
        "Model",
        options=models if models else [default_model],
        index=0,
    )

    if not client.is_available():
        st.warning(
            "Ollama is not running. Start it with `ollama serve` and pull a "
            "model with `ollama pull llama3.2`."
        )
    elif not model_is_installed(model, models):
        st.warning(f"Model `{model}` is not pulled yet.")
        if st.button("Pull model"):
            with st.spinner(f"Pulling {model}..."):
                ok, message = pull_model(model)
            if ok:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    if "history" not in st.session_state:
        st.session_state.history = []

    for msg in st.session_state.history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Say something..."):
        st.session_state.history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    reply = client.chat(
                        model,
                        build_messages(st.session_state.history[:-1], prompt),
                    )
                except Exception as exc:
                    reply = "Could not reach Ollama: " + str(exc)
            st.markdown(reply)
        st.session_state.history.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
