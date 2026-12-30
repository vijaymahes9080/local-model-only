<div align="center">

# Local AI — Qwen3-VL-8B Abliterated

**Private, Low-RAM Multimodal Chatbot, Coding Assistant & Vision API**  
*Powered by Python (`llama-cpp-python`) + FastAPI — No Ollama or external server required*

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Model](https://img.shields.io/badge/Model-Qwen3--VL--8B--Abliterated-2563EB?style=flat-square)](https://huggingface.co/mradermacher/Qwen3-VL-8B-Instruct-abliterated-v2.0-GGUF)
[![License: MIT](https://img.shields.io/badge/License-MIT-16A34A?style=flat-square)](LICENSE)

![Local AI Project Showcase](image.png)

</div>

---

## Architecture

```mermaid
flowchart LR
    A["run.bat (One-Click Launcher)"] --> B["download_model.py (Q4_K_M + mmproj)"]
    B --> C["model_engine.py (llama-cpp-python)"]
    C --> D["app.py (FastAPI + SSE Streaming)"]
    E["tools.py (Workspace & System Tools)"] --> D
    D --> F["static/index.html (Web UI: Chat / Coding / Vision)"]
    D --> G["/v1/chat/completions (OpenAI-Compatible API)"]
```

## Key Features
- **Zero Background Bloat:** Runs directly inside Python (`llama-cpp-python`)—memory is freed as soon as you close it.
- **One-Click Launch (`run.bat`):** Automatically creates `venv`, installs dependencies, downloads `Qwen3-VL-8B-Instruct-abliterated-v2.0 (Q4_K_M)` + `mmproj`, and opens `http://127.0.0.1:8000`.
- **Multimodal Vision:** Upload images/screenshots directly in the Web UI for analysis and OCR.
- **Real-Time Workspace Tools:** Reads workspace files and system info on demand (`tools.py`).
- **Reusable Across Projects:** Connect any app to `/v1/chat/completions` or import `LocalLLM` from `model_engine.py`.

## Quick Start (Windows)
1. Double-click `run.bat`.
2. Wait for the initial setup and model download into `models/`.
3. Start chatting at `http://127.0.0.1:8000`.

## Reuse in Other Python Projects
```python
from model_engine import LocalLLM

llm = LocalLLM()
for token in llm.stream_chat([{"role": "user", "content": "Write a Python binary search."}]):
    print(token, end="", flush=True)
```

## License
MIT License — Copyright (c) 2026 Vijay Mahes. See [LICENSE](LICENSE).
