# LinkedIn Post — Local AI (Qwen3-VL-8B Abliterated)

> **Attach:** `image.png`

---

🚀 **Built a 100% Private, Local Multimodal AI Assistant in Python — No Ollama or Heavy Background Servers Needed!**

I wanted to run **Qwen3-VL-8B Abliterated (Q4_K_M GGUF)** locally for coding, chat, and image analysis without installing background daemons that eat up RAM. So I built a clean, one-click Python solution using `llama-cpp-python` and `FastAPI`.

### ✨ What it does:
- ⚡ **One-Click Setup (`run.bat`):** Automatically creates a virtual environment, installs dependencies, downloads the GGUF model + `mmproj` vision projector, and launches the Web UI.
- 💻 **Coding & General Chat:** Real-time token streaming via Server-Sent Events (SSE).
- 🖼️ **Vision Support:** Upload screenshots or images directly in the browser for analysis and OCR.
- 🛠️ **Real-Time Workspace Tools:** Built-in helpers to inspect local project files and system info.
- 🔌 **Reusable Everywhere:** Exposes an OpenAI-compatible `/v1/chat/completions` endpoint and a clean `LocalLLM` Python class so any other project can share the same local model.

🔗 **GitHub Repository:** https://github.com/vijaymahes9080/local_AI_Uncensored_model

#LocalAI #Python #Qwen3VL #LlamaCpp #FastAPI #OpenSource #ArtificialIntelligence #MachineLearning #DeveloperTools
