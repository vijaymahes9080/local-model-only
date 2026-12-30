import os
from pathlib import Path
from typing import Iterator
from llama_cpp import Llama

MODELS_DIR = Path(__file__).parent / "models"


def _get_vision_handler(mmproj_path: Path):
    """Load the best available vision chat handler from llama_cpp, or None if unsupported."""
    for handler_name in ("Qwen25VLChatHandler", "Llava15ChatHandler"):
        try:
            mod = __import__("llama_cpp.llama_chat_format", fromlist=[handler_name])
            handler_cls = getattr(mod, handler_name, None)
            if handler_cls is not None:
                return handler_cls(clip_model_path=str(mmproj_path))
        except Exception as exc:
            print(f"[WARN] {handler_name} could not load {mmproj_path.name}: {exc}")
    return None


class LocalLLM:
    """Reusable wrapper around llama-cpp-python for Qwen3-VL-8B-Abliterated."""

    def __init__(self, n_ctx: int = 4096, n_gpu_layers: int = -1):
        existing_ggufs = list(MODELS_DIR.glob("*.gguf"))
        main_model = next(
            (p for p in existing_ggufs if "qwen2.5" in p.name.lower() and "q4_k_m" in p.name.lower()),
            None,
        ) or next(
            (p for p in existing_ggufs if "q4_k_m" in p.name.lower() and "mmproj" not in p.name.lower()),
            None,
        )
        if not main_model:
            raise FileNotFoundError(
                f"No Q4_K_M .gguf model found in {MODELS_DIR}. Run download_model.py first."
            )

        mmproj = next((p for p in existing_ggufs if "mmproj" in p.name.lower()), None)
        chat_handler = _get_vision_handler(mmproj) if mmproj else None

        threads = max(2, (os.cpu_count() or 4) - 1)
        self.model_name = main_model.name
        self.vision_enabled = chat_handler is not None

        self.llm = Llama(
            model_path=str(main_model),
            chat_handler=chat_handler,
            n_ctx=n_ctx,
            n_gpu_layers=n_gpu_layers,
            n_threads=threads,
            verbose=False,
        )

    def stream_chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> Iterator[str]:
        """Stream text tokens from the local model."""
        stream = self.llm.create_chat_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        for chunk in stream:
            delta = chunk["choices"][0].get("delta", {})
            content = delta.get("content")
            if content:
                yield content

    def chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> dict:
        """Non-streaming chat completion (OpenAI-compatible response)."""
        return self.llm.create_chat_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=False,
        )
