# Contributing to xylos-llm-apps

Thanks for contributing! This repo keeps a strict quality bar so that
every app actually runs. Please read this before opening a PR.

## Quality bar for a new app

Every new app must meet all of these:

1. **Ollama-first**: the default path runs against a local Ollama model.
   No paid API key is required to try the app. Paid providers may be
   offered as an opt-in extra, never as the default.
2. **One app per idea**: check `apps.json` first. If an app already covers
   your idea, improve that app instead of adding a duplicate.
3. **Pinned requirements**: every line in `requirements.txt` pins an exact
   version with `==`. No open ranges.
4. **Per-app README**: what the app does, how to run it (`ollama pull`,
   `pip install -r requirements.txt`, `streamlit run app.py`), and what
   model it needs.
5. **`.env.example`**: list `OLLAMA_BASE_URL` and `OLLAMA_MODEL` with
   their defaults.
6. **Smoke test**: a `test_<app-id>.py` in the app folder (for example
   `test_local_chat.py`, with hyphens as underscores). The app's
   `app.py` must expose `smoke_check()` (pure logic only) and `main()`
   (the Streamlit UI, with the Streamlit import inside `main()`).
   The smoke test must pass with no Ollama server running. The test file
   has a unique name per app because pytest collects test files by
   basename; a shared `test_smoke.py` name collides across apps.
7. **Small and focused**: one main file plus helpers where needed, under
   about 200 lines for `app.py`. No extra frameworks, no heavy deps.
8. **Registry entry**: add the app to `apps.json` (id, name, description,
   folder, tags, requires_model). The root test suite fails CI if the
   registry and the folders on disk disagree.

## How to add an app

```bash
cp -r apps/local-chat apps/my-new-app
# rewrite app.py, README.md, requirements.txt, .env.example, test_smoke.py
# add the app to apps.json
python -m pytest -q
```

## Style

- Python 3.10+ compatible, standard library first.
- Never use an em dash or en dash anywhere; use a hyphen "-" instead.
- Keep UI text short and plain.

## Pull requests

- One focused change per PR.
- Add an entry under Unreleased in [CHANGELOG.md](CHANGELOG.md) for user-visible changes.
- Run `python -m pytest -q` before opening a PR and make sure it passes.
- Describe what the app does, which model it needs, and confirm you ran
  it end to end with Ollama.
