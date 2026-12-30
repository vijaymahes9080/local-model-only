import asyncio
import json
from pathlib import Path
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from model_engine import LocalLLM
from tools import build_tool_context, get_system_info, list_workspace_files, read_workspace_file

app = FastAPI(title="Local Qwen3-VL-8B Abliterated Assistant")
STATIC_DIR = Path(__file__).parent / "static"
STATIC_DIR.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

_llm_instance: LocalLLM | None = None
_inference_lock = asyncio.Semaphore(1)


def get_llm() -> LocalLLM:
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = LocalLLM()
    return _llm_instance


SYSTEM_PROMPTS = {
    "chat": "You are a sharp, direct AI assistant. Give accurate, well-structured answers without unnecessary filler.",
    "coding": (
        "You are a principal software engineer. Provide clean, production-ready code, "
        "strong edge-case reasoning, and concise explanations—no fluff."
    ),
    "vision": (
        "You are a multimodal vision-language assistant. "
        "Analyze images accurately, extract text/details precisely, and answer concisely."
    ),
}


class ChatRequest(BaseModel):
    messages: list[dict[str, Any]]
    mode: str = "coding"
    use_tools: bool = True
    temperature: float = 0.7
    max_tokens: int = 2048
    image_data_url: str | None = None


class OpenAIChatRequest(BaseModel):
    model: str = "qwen3-vl-8b-abliterated"
    messages: list[dict[str, Any]]
    temperature: float = 0.7
    max_tokens: int = 2048
    stream: bool = False


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health():
    try:
        llm = get_llm()
        return {
            "status": "ready",
            "model": llm.model_name,
            "vision_enabled": llm.vision_enabled,
            "system": get_system_info(),
        }
    except Exception as exc:
        return {"status": "error", "detail": str(exc)}


@app.get("/api/models")
def api_list_models():
    models_dir = Path(__file__).parent / "models"
    ggufs = [p.name for p in models_dir.glob("*.gguf") if "mmproj" not in p.name.lower()]
    llm = get_llm()
    return {"active": llm.model_name, "available": ggufs, "vision_enabled": llm.vision_enabled}


class CompactRequest(BaseModel):
    messages: list[dict[str, Any]]


@app.post("/api/compact")
def api_compact(req: CompactRequest):
    """Compact older conversation turns into a concise summary to save context window."""
    if len(req.messages) <= 2:
        return {"messages": req.messages, "compacted": False}
    older = req.messages[:-2]
    recent = req.messages[-2:]
    summary_lines = []
    for m in older:
        role = m.get("role", "user")
        content = str(m.get("content", ""))[:180].replace("\n", " ")
        summary_lines.append(f"- {role}: {content}")
    summary_msg = {
        "role": "system",
        "content": "Compacted conversation memory:\n" + "\n".join(summary_lines),
    }
    return {"messages": [summary_msg] + recent, "compacted": True}


@app.get("/api/tools/files")
def api_list_files():
    return {"files": list_workspace_files()}


@app.get("/api/tools/read")
def api_read_file(path: str):
    return {"path": path, "content": read_workspace_file(path)}


@app.post("/api/chat/stream")
def chat_stream(req: ChatRequest):
    llm = get_llm()
    sys_prompt = SYSTEM_PROMPTS.get(req.mode, SYSTEM_PROMPTS["chat"])

    messages: list[dict[str, Any]] = [{"role": "system", "content": sys_prompt}]

    # Inject real-time workspace tool context if enabled
    if req.use_tools and req.messages:
        last_text = str(req.messages[-1].get("content", ""))
        tool_ctx = build_tool_context(last_text)
        messages.append({"role": "system", "content": f"Real-Time Workspace Context:\n{tool_ctx}"})

    for msg in req.messages[:-1]:
        messages.append(msg)

    # Handle optional image attachment on the latest user message
    if req.messages:
        last_msg = dict(req.messages[-1])
        if req.image_data_url and llm.vision_enabled:
            text_part = str(last_msg.get("content", ""))
            last_msg["content"] = [
                {"type": "image_url", "image_url": {"url": req.image_data_url}},
                {"type": "text", "text": text_part},
            ]
        messages.append(last_msg)

    def event_generator():
        try:
            for token in llm.stream_chat(
                messages=messages,
                temperature=req.temperature,
                max_tokens=req.max_tokens,
            ):
                yield f"data: {json.dumps({'token': token})}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.post("/v1/chat/completions")
def openai_compat(req: OpenAIChatRequest):
    """OpenAI-compatible endpoint so any external project can reuse this local model."""
    llm = get_llm()
    if req.stream:
        def sse_gen():
            for token in llm.stream_chat(req.messages, req.temperature, req.max_tokens):
                chunk = {"choices": [{"delta": {"content": token}}]}
                yield f"data: {json.dumps(chunk)}\n\n"
            yield "data: [DONE]\n\n"
        return StreamingResponse(sse_gen(), media_type="text/event-stream")

    try:
        return llm.chat(req.messages, req.temperature, req.max_tokens)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
