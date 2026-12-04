# xylos-llm-apps

[![CI](https://github.com/Xylos-Labs/xylos-llm-apps/actions/workflows/ci.yml/badge.svg)](https://github.com/Xylos-Labs/xylos-llm-apps/actions/workflows/ci.yml)
[![GitHub stars](https://img.shields.io/github/stars/Xylos-Labs/xylos-llm-apps?style=flat)](https://github.com/Xylos-Labs/xylos-llm-apps/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/Xylos-Labs/xylos-llm-apps?style=flat)](https://github.com/Xylos-Labs/xylos-llm-apps/network/members)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)

A curated collection of small, **local-first** LLM apps that run free with
[Ollama](https://ollama.com). No paid API key is needed for the default
path of any app.

This repo is inspired by
[awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps), but
with a strict quality bar that fixes its weak spots:

- **Local-first**: every app runs against a local Ollama model. Paid keys
  are never required to try an app.
- **Tested**: every app has a smoke test that runs in CI without a model
  server, and CI runs on Python 3.10, 3.11 and 3.12.
- **Pinned dependencies**: every `requirements.txt` pins exact versions,
  so installs do not drift and break.
- **One app per idea**: no duplicates. If two apps do the same thing, the
  better one stays and the other goes.
- **Registry checked in CI**: the table below and the app folders are
  checked against `apps.json`, the source of truth for the registry.

## Apps

| App | What it does | Folder | Free / local | Smoke test |
| --- | --- | --- | --- | --- |
| Local Chat | Chat with a local Ollama model, with history | `apps/local-chat` | yes | passing |
| PDF RAG | Ask questions over your PDFs (local retrieval + Ollama) | `apps/pdf-rag` | yes | passing |
| Travel Planner | Day-by-day travel itinerary from a local model | `apps/travel-planner` | yes | passing |
| Code Reviewer | Structured code review (bugs, security, performance, style) | `apps/code-reviewer` | yes | passing |
| Text Summarizer | Short paragraph or bullet summary of pasted text | `apps/text-summarizer` | yes | passing |

## Quickstart

```bash
# 1. Install Ollama (https://ollama.com) and pull a model
ollama pull llama3.2

# 2. Pick an app and run it
cd apps/local-chat
pip install -r requirements.txt
streamlit run app.py
```

Each app also accepts `OLLAMA_BASE_URL` and `OLLAMA_MODEL` (see its
`.env.example`) if your Ollama server runs somewhere else.

## Theme

A shared dark theme is provided via `.streamlit/config.toml` at the repo root.
Run Streamlit from the repository root (or set `STREAMLIT_CONFIG`) to use it.

To switch back to the light theme, delete or rename `.streamlit/config.toml`
or override the theme in your local Streamlit settings.

## Run the tests

```bash
pip install -e ".[dev]"
python -m pytest -q
```

The suite validates `apps.json` against the table above and the folders on disk, checks that
requirements are pinned, and runs every app's smoke test. No Ollama
server is needed.

## Contribute a new app

Read [CONTRIBUTING.md](CONTRIBUTING.md) first. The short version: one app
per idea, Ollama-first, pinned requirements, a per-app README with run
steps, a `.env.example`, and a smoke test that passes without a model
running. PRs that add a paid-key-only app will not be accepted.

## Contributors

Thanks to everyone who has contributed!

[![Contributors](https://contrib.rocks/image?repo=Xylos-Labs/xylos-llm-apps)](https://github.com/Xylos-Labs/xylos-llm-apps/graphs/contributors)

Want to help? See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache-2.0. See [LICENSE](LICENSE).
