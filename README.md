<div align="center">

![Local AI × OpenCode — Light Theme Hero Banner](image.png)

# Local AI × OpenCode

**Zero-Bloat, Models-Only Multimodal Setup (Uncensored / Abliterated) for Terminal Coding Agents**

[![Model](https://img.shields.io/badge/Model-Qwen3--VL--8B--Abliterated-2563EB?style=for-the-badge&labelColor=F8FAFC)](https://huggingface.co/mradermacher/Qwen3-VL-8B-Instruct-abliterated-v2.0-GGUF)
[![OpenCode](https://img.shields.io/badge/OpenCode-Local%20Provider%20Ready-059669?style=for-the-badge&labelColor=F8FAFC)](opencode.json)
[![Theme](https://img.shields.io/badge/Setup-Models%20Only-0F172A?style=for-the-badge&labelColor=F1F5F9)](#retained-model-files)
[![License](https://img.shields.io/badge/License-MIT-475569?style=for-the-badge&labelColor=F8FAFC)](LICENSE)

</div>

---

## Overview

This repository strips a full local AI web app down to **only what matters for OpenCode**: both `Qwen3-VL-8B-Instruct-abliterated-v2.0` (**uncensored / abliterated**) `.gguf` model files and a clean `opencode.json` provider config — **no frontend, no FastAPI wrapper, no Python `venv`, and no bundled executables.**

![Before vs After Cleanup — Models-Only Bento Overview](assets/bento-overview.png)

---

## Architecture Flow

![Local AI to OpenCode Architecture Diagram](assets/architecture.png)

| Stage | Artifact | Purpose |
| :--- | :--- | :--- |
| **1. Model Weights** | `models/*.gguf` | Local LLM (`Q4_K_M`) + Vision Projector (`mmproj-Q8_0`) |
| **2. Provider Config** | [`opencode.json`](opencode.json) | Registers `local/qwen3-vl-8b-abliterated` via `@ai-sdk/openai-compatible` |
| **3. OpenCode CLI** | `~/.config/opencode/opencode.json` | Makes the model selectable globally under `/models` |

---

## Retained Model Files

![Two Files, One Multimodal Local Model — Qwen3-VL-8B Abliterated](assets/multimodal-card.png)

| File | Role | Format | Size |
| :--- | :--- | :--- | :--- |
| `models/Qwen3-VL-8B-Instruct-abliterated-v2.0.Q4_K_M.gguf` | Main LLM weights (**uncensored / abliterated**, text & code) | GGUF `Q4_K_M` | ~4.68 GiB |
| `models/Qwen3-VL-8B-Instruct-abliterated-v2.0.mmproj-Q8_0.gguf` | Vision projector (images & OCR) | GGUF `Q8_0` | ~0.70 GiB |

---

## OpenCode Connection

[`opencode.json`](opencode.json) (also installed globally at `%USERPROFILE%\.config\opencode\opencode.json`) registers the local model alongside OpenCode's built-in models, with both text and image input enabled:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "model": "local/qwen3-vl-8b-abliterated",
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

### Quick Start (Windows)

![Quick Start — Zero-Bloat Local AI](assets/quick-start.png)

1. Double-click [`start_model.bat`](start_model.bat) — runs headlessly (no web UI, no Python, no `venv`, no system install) and downloads portable `bin\koboldcpp.exe` on first run if missing.
2. Wait ~25 seconds until you see `[OK] Model server is READY on http://127.0.0.1:5001/v1`.
3. Open a terminal and run:
   ```powershell
   opencode -m local/qwen3-vl-8b-abliterated
   ```

> **Note:** Both `.gguf` files in `models/` and `bin/koboldcpp.exe` are excluded via `.gitignore`. `mmproj-Q8_0.gguf` is a vision projector add-on loaded alongside `Q4_K_M.gguf` so the single OpenCode entry handles both text and images.

---

## Project Showcase

- **Hero Banner:** [`image.png`](image.png)
- **LinkedIn Post Draft:** [`linkedin.md`](linkedin.md)

## License

MIT License — see [LICENSE](LICENSE).
