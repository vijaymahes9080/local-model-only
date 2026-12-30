# Local AI — Qwen3-VL-8B Abliterated

A lightweight, privacy-first local AI Chatbot, Coding Assistant, and Vision (Image Analysis) web application powered by **Python (`llama-cpp-python`)** and **Qwen3-VL-8B-Instruct-abliterated-v2.0 (GGUF Q4_K_M)** — with no Ollama or external server installation required.

## Features
- **One-Click Launch (`run.bat`):** Automatically creates a Python `venv`, installs dependencies, downloads the GGUF model + `mmproj` vision projector, and opens the Web UI.
- **Real-Time Streaming:** FastAPI + Server-Sent Events (SSE) for instant token-by-token responses.
- **Multimodal Vision:** Upload images directly in the chat for analysis, OCR, and visual Q&A.
- **Workspace Tools:** Built-in local tools (`tools.py`) to inspect workspace files and system info in real time.
- **Reusable Across Projects:** Includes an OpenAI-compatible `/v1/chat/completions` endpoint and a standalone `LocalLLM` Python class (`model_engine.py`).

## Quick Start (Windows)
1. Double-click `run.bat`.
2. Wait for the initial dependency setup and model download (`models/`).
3. Open `http://127.0.0.1:8000` in your browser (opens automatically).

## Reuse in Other Python Projects
```python
from model_engine import LocalLLM

llm = LocalLLM()
for token in llm.stream_chat([{"role": "user", "content": "Write a Python binary search."}]):
    print(token, end="", flush=True)
```

## License
MIT License — see [LICENSE](LICENSE).
