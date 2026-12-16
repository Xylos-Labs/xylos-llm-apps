# Local Chat

Chat with a local Ollama model, with conversation history. No paid API
key is needed.

## Run

```bash
ollama pull llama3.2
pip install -r requirements.txt
streamlit run app.py
```

## Export a chat

After sending a message and receiving a reply, select **Download chat as
Markdown** to save the current conversation as `local-chat.md`. The file
contains the user and assistant messages in order. Download before
reloading the page if you want to keep a copy.

## Config

Copy `.env.example` to `.env` and edit it if your Ollama server runs
somewhere else:

- `OLLAMA_BASE_URL` - Ollama server URL (default http://localhost:11434)
- `OLLAMA_MODEL` - default model (default llama3.2)
