---
name: New app proposal
about: Propose a new local-first LLM app for xylos-llm-apps
title: ''
labels: enhancement
assignees: ''
---

## App idea

One sentence: what does this app do?

## What it does

A short description of the app. What does the user type or upload,
and what do they get back?

## Why local-first?

Why does this app fit this repo? It must run against a local Ollama
model with no paid API key on the default path.

## Ollama model needed

For example `llama3.2`. Say if the app needs a bigger or special model
and why.

## Acceptance criteria

- [ ] New folder `apps/<app-id>/` with `app.py`, `requirements.txt`
      (all versions pinned with `==`), `README.md`, `.env.example`,
      and `test_<app_id>.py`.
- [ ] `app.py` exposes `smoke_check()` (pure logic) and `main()`
      (Streamlit UI, Streamlit import inside `main()`).
- [ ] Smoke test passes with no Ollama server running.
- [ ] App added to `apps.json` (id, name, description, folder, tags,
      requires_model) and the root README registry.
- [ ] `python -m pytest -q` passes.
- [ ] No duplicate: checked `apps.json` first, no existing app covers
      this idea.

## Example

An example input and the output the app should produce.

## Extra context

Anything else that might help, for example a similar app elsewhere.
