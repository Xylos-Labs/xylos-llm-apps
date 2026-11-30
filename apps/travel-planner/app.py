"""Travel Planner: day-by-day itinerary from a local model.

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


def build_prompt(destination, days, interests, budget):
    """Build the itinerary prompt (pure function)."""
    interests_text = ", ".join(interests) if interests else "general sightseeing"
    return (
        "You are a travel planner. Create a day-by-day itinerary for a trip to "
        + destination
        + " lasting "
        + str(days)
        + " days. Interests: "
        + interests_text
        + ". Budget: "
        + budget
        + ". For each day, give a short heading starting with 'Day N', "
        "then 3-5 activities with rough times. Keep it practical and concise."
    )


def parse_days(plan_text):
    """Split a plan into per-day sections (pure function)."""
    parts = re.split(r"(?m)^Day\s+\d+", plan_text)
    days = [p.strip() for p in parts[1:] if p.strip()]
    return days


def smoke_check():
    """Runs without an Ollama server; checks prompt and parsing."""
    prompt = build_prompt("Colombo", 3, ["food", "beaches"], "mid-range")
    assert "Colombo" in prompt
    assert "3 days" in prompt
    assert "food" in prompt and "beaches" in prompt
    assert "mid-range" in prompt
    sample = "Intro\nDay 1\nVisit the market.\nDay 2\nGo to the beach."
    days = parse_days(sample)
    assert len(days) == 2
    assert "market" in days[0] and "beach" in days[1]
    assert get_model()
    return True


def main():
    import streamlit as st

    st.set_page_config(page_title="Travel Planner")
    st.title("Travel Planner (local)")

    client = OllamaClient()
    if not client.is_available():
        st.warning(
            "Ollama is not running. Start it with `ollama serve` and pull a "
            "model with `ollama pull llama3.2`."
        )

    destination = st.text_input("Destination", placeholder="Colombo")
    days = st.slider("Days", min_value=1, max_value=14, value=3)
    interests = st.multiselect(
        "Interests",
        ["food", "beaches", "history", "nature", "shopping", "nightlife"],
        default=["food"],
    )
    budget = st.selectbox("Budget", ["budget", "mid-range", "luxury"])

    if st.button("Plan my trip") and destination.strip():
        with st.spinner("Planning..."):
            try:
                plan = client.chat(
                    get_model(),
                    [
                        {
                            "role": "user",
                            "content": build_prompt(
                                destination, days, interests, budget
                            ),
                        }
                    ],
                )
            except Exception as exc:
                plan = "Could not reach Ollama: " + str(exc)
        st.markdown(plan)


if __name__ == "__main__":
    main()
