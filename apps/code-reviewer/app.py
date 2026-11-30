"""Code Reviewer: paste code, get a structured review.

Runs free with Ollama. No paid API key is needed.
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
MAX_CODE_CHARS = 12000


def build_prompt(code, language):
    """Build the review prompt (pure function)."""
    return (
        "You are a careful code reviewer. Review the following "
        + language
        + " code and return a structured review with these sections: "
        "Bugs, Security, Performance, Style. Under each section list "
        "findings as bullet lines starting with '- '. Be specific and "
        "quote the relevant line when you can.\n\nCode:\n```"
        + language
        + "\n"
        + code
        + "\n```"
    )


def parse_findings(review_text):
    """Extract bullet findings per section (pure function)."""
    sections = {}
    current = None
    for line in review_text.splitlines():
        heading = re.match(r"^#{1,3}\s*(.+?)\s*$", line.strip())
        if heading:
            current = heading.group(1).strip()
            sections.setdefault(current, [])
            continue
        if line.strip().startswith("- ") and current is not None:
            sections[current].append(line.strip()[2:].strip())
    return sections


def smoke_check():
    """Runs without an Ollama server; checks prompt and parsing."""
    code = "def add(a, b):\n    return a + b\n"
    prompt = build_prompt(code, "python")
    assert "python" in prompt and "return a + b" in prompt
    assert "Bugs" in prompt and "Security" in prompt
    sample = "## Bugs\n- Off-by-one in the loop.\n## Style\n- Use snake_case."
    findings = parse_findings(sample)
    assert findings["Bugs"] == ["Off-by-one in the loop."]
    assert findings["Style"] == ["Use snake_case."]
    assert get_model()
    return True


def main():
    import streamlit as st

    st.set_page_config(page_title="Code Reviewer")
    st.title("Code Reviewer (local)")

    client = OllamaClient()
    if not client.is_available():
        st.warning(
            "Ollama is not running. Start it with `ollama serve` and pull a "
            "model with `ollama pull llama3.2`."
        )

    language = st.selectbox(
        "Language",
        ["python", "javascript", "typescript", "java", "go", "rust", "other"],
    )
    code = st.text_area("Paste your code", height=250)

    if st.button("Review code") and code.strip():
        code = code[:MAX_CODE_CHARS]
        with st.spinner("Reviewing..."):
            try:
                review = client.chat(
                    get_model(),
                    [{"role": "user", "content": build_prompt(code, language)}],
                )
            except Exception as exc:
                review = "Could not reach Ollama: " + str(exc)
        st.markdown(review)


if __name__ == "__main__":
    main()
