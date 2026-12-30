import json
import urllib.request
from pathlib import Path
from typing import Iterator

MODELS_DIR = Path(__file__).parent / "models"
KOBOLD_API_URL = "http://127.0.0.1:5001/v1/chat/completions"


class LocalLLM:
    """Client wrapper talking to local KoboldCpp server for Qwen3-VL-8B-Abliterated."""

    def __init__(self, api_url: str = KOBOLD_API_URL):
        self.api_url = api_url
        existing_ggufs = list(MODELS_DIR.glob("*.gguf"))
        main_model = next(
            (p for p in existing_ggufs if "q4_k_m" in p.name.lower() and "mmproj" not in p.name.lower()),
            None,
        )
        mmproj = next((p for p in existing_ggufs if "mmproj" in p.name.lower()), None)
        self.model_name = main_model.name if main_model else "Qwen3-VL-8B-Abliterated"
        self.vision_enabled = mmproj is not None

    def is_ready(self) -> bool:
        """Check if the local KoboldCpp engine is reachable and ready."""
        models_url = self.api_url.replace("/v1/chat/completions", "/v1/models")
        try:
            with urllib.request.urlopen(models_url, timeout=2) as resp:
                return resp.status == 200
        except Exception:
            return False

    def stream_chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> Iterator[str]:
        """Stream text tokens from the local KoboldCpp OpenAI-compatible endpoint."""
        payload = json.dumps({
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }).encode("utf-8")

        req = urllib.request.Request(
            self.api_url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=300) as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line.startswith("data: "):
                    continue
                data = line[6:].strip()
                if data == "[DONE]":
                    break
                chunk = json.loads(data)
                delta = chunk.get("choices", [{}])[0].get("delta", {})
                content = delta.get("content")
                if content:
                    yield content

    def chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> dict:
        """Non-streaming chat completion."""
        payload = json.dumps({
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }).encode("utf-8")

        req = urllib.request.Request(
            self.api_url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=300) as resp:
            return json.loads(resp.read().decode("utf-8"))
