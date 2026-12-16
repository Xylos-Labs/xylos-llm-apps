# Local Chat

Chat with a local Ollama model, with conversation history. No paid API
key is needed.

## Run

```bash
ollama pull llama3.2
pip install -r requirements.txt
streamlit run app.py
```

If the selected model is not pulled yet, the app shows a "Pull model"
button that runs `ollama pull <model>` and reports success or the error.

## Config

Copy `.env.example` to `.env` and edit it if your Ollama server runs
somewhere else:

- `OLLAMA_BASE_URL` - Ollama server URL (default http://localhost:11434)
- `OLLAMA_MODEL` - default model (default llama3.2)
