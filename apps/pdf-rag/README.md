# PDF RAG

Ask questions over your PDFs using local chunking, keyword retrieval
and Ollama. No paid vector database and no paid API key are needed.

## Run

```bash
ollama pull llama3.2
pip install -r requirements.txt
streamlit run app.py
```

## Notes

Expand **Retrieved passages** under the answer to see the exact chunks
sent to Ollama. Compare the answer with those excerpts when you need to
verify a detail.

PDF text extraction is intentionally simple and works best with
text-based PDFs. You can also paste text directly instead of uploading
a file.

## Config

Copy `.env.example` to `.env` and edit it if needed:

- `OLLAMA_BASE_URL` - Ollama server URL (default http://localhost:11434)
- `OLLAMA_MODEL` - default model (default llama3.2)
