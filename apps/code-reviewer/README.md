# Code Reviewer

Paste code and get a structured review (bugs, security, performance,
style) from a local Ollama model. No paid API key is needed.

## Run

```bash
ollama pull llama3.2
pip install -r requirements.txt
streamlit run app.py
```

## Config

Copy `.env.example` to `.env` and edit it if needed:

- `OLLAMA_BASE_URL` - Ollama server URL (default http://localhost:11434)
- `OLLAMA_MODEL` - default model (default llama3.2)
