# LinkedIn Post — Local AI × OpenCode (Models-Only Setup)

**Suggested image attachment:** `image.png`

---

I stripped my local AI repo down to the essentials — **zero web UI, zero Python bloat, zero bundled executables.** Just the model weights and a clean OpenCode configuration.

When you already live in the terminal with **OpenCode**, a custom chat frontend, FastAPI wrapper, and extra virtual environment just get in the way.

### What I Kept
- **Main LLM:** `Qwen3-VL-8B-Instruct-abliterated-v2.0.Q4_K_M.gguf` (~5.03 GB, **uncensored / abliterated**)
- **Vision Projector:** `Qwen3-VL-8B-Instruct-abliterated-v2.0.mmproj-Q8_0.gguf` (~752 MB)
- **OpenCode Config:** `opencode.json` (both in the repo and globally in `~/.config/opencode/opencode.json`)

### What I Removed
- Custom HTML/JS web frontend (`static/index.html`)
- FastAPI server & HTTP wrapper (`app.py`, `model_engine.py`, `tools.py`)
- Python `venv/`, launcher scripts, and bundled `koboldcpp.exe` (~584 MB)

### How It Connects to OpenCode
```json
{
  "$schema": "https://opencode.ai/config.json",
  "model": "local/qwen3-vl-8b-abliterated",
  "small_model": "local/qwen3-vl-8b-abliterated",
  "enabled_providers": ["local"],
  "provider": {
    "local": {
      "name": "Local AI",
      "npm": "@ai-sdk/openai-compatible",
      "options": {
        "baseURL": "http://127.0.0.1:5001/v1",
        "apiKey": "not-needed"
      },
      "models": {
        "qwen3-vl-8b-abliterated": {
          "name": "Qwen3-VL-8B-Abliterated (Text + Vision)",
          "modalities": {
            "input": ["text", "image"],
            "output": ["text"]
          }
        }
      }
    }
  }
}
```

Double-click `start_model.bat` to launch the headless local server (no frontend, no Python, no system install), then run `opencode -m local/qwen3-vl-8b-abliterated`. Both `Q4_K_M.gguf` and `mmproj-Q8_0.gguf` load together so OpenCode gets text + vision under one local model.

Less boilerplate. Cleaner repo. Plug-and-play with OpenCode.

How are you organizing your local LLM setups for terminal coding agents?

#LocalAI #OpenCode #Qwen #UncensoredLLM #GGUF #AIEngineering #OpenSource #DeveloperTools #LLM
