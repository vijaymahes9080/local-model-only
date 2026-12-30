import os
import platform
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()


def get_system_info() -> dict:
    """Return basic OS, CPU, and Python runtime information."""
    return {
        "os": f"{platform.system()} {platform.release()}",
        "architecture": platform.machine(),
        "python": platform.python_version(),
        "cpu_count": os.cpu_count() or 4,
        "workspace": str(BASE_DIR),
    }


def list_workspace_files(max_files: int = 50) -> list[str]:
    """List files in the current workspace, excluding venv, models, and hidden dirs."""
    ignored = {"venv", ".venv", "__pycache__", ".git", "models", "node_modules"}
    results: list[str] = []
    for root, dirs, files in os.walk(BASE_DIR):
        dirs[:] = [d for d in dirs if d not in ignored and not d.startswith(".")]
        for file in files:
            rel = Path(root, file).relative_to(BASE_DIR)
            results.append(str(rel))
            if len(results) >= max_files:
                return results
    return results


def read_workspace_file(relative_path: str, max_chars: int = 6000) -> str:
    """Safely read a text file inside the workspace."""
    target = (BASE_DIR / relative_path).resolve()
    if not str(target).startswith(str(BASE_DIR)):
        return "[ERROR] Access denied: path is outside workspace."
    if not target.is_file():
        return f"[ERROR] File not found: {relative_path}"
    try:
        content = target.read_text(encoding="utf-8", errors="replace")
        if len(content) > max_chars:
            return content[:max_chars] + f"\n... [truncated, total {len(content)} chars]"
        return content
    except Exception as exc:
        return f"[ERROR] Could not read file: {exc}"


def search_in_files(query: str, max_hits: int = 10) -> list[str]:
    """Search for a keyword across workspace text files."""
    hits: list[str] = []
    if not query.strip():
        return hits
    for rel in list_workspace_files(max_files=40):
        content = read_workspace_file(rel, max_chars=8000)
        for idx, line in enumerate(content.splitlines(), start=1):
            if query.lower() in line.lower():
                hits.append(f"{rel}:{idx}: {line.strip()[:120]}")
                if len(hits) >= max_hits:
                    return hits
    return hits


def build_tool_context(user_prompt: str, max_total_chars: int = 4500) -> str:
    """Build token-budgeted real-time context from workspace tools."""
    files = list_workspace_files(max_files=30)
    info = get_system_info()
    context_parts = [
        f"[Real-Time System Info] OS: {info['os']}, CPUs: {info['cpu_count']}, Workspace: {info['workspace']}",
        f"[Workspace Files] {', '.join(files) if files else 'None'}",
    ]
    used = sum(len(p) for p in context_parts)
    for f in files:
        if f.lower() in user_prompt.lower() and used < max_total_chars:
            budget = min(2500, max_total_chars - used)
            snippet = read_workspace_file(f, max_chars=budget)
            part = f"[File Content: {f}]\n{snippet}"
            context_parts.append(part)
            used += len(part)
    return "\n".join(context_parts)
