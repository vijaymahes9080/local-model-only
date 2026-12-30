import os
import sys
from pathlib import Path
from huggingface_hub import HfApi, hf_hub_download

REPO_ID = "mradermacher/Qwen3-VL-8B-Instruct-abliterated-v2.0-GGUF"
MODELS_DIR = Path(__file__).parent / "models"


def find_target_files(repo_id: str) -> tuple[str, str | None]:
    """Find the Q4_K_M GGUF and matching mmproj file in the Hugging Face repo."""
    api = HfApi()
    files = api.list_repo_files(repo_id=repo_id)

    gguf_files = [f for f in files if f.lower().endswith(".gguf")]
    main_model = next(
        (f for f in gguf_files if "q4_k_m" in f.lower() and "mmproj" not in f.lower()),
        None,
    )
    if not main_model:
        raise FileNotFoundError(
            f"Could not find a Q4_K_M GGUF file in {repo_id}. Available: {gguf_files}"
        )

    # Prefer Q8_0 mmproj for best vision quality/size balance, fallback to f16 or any mmproj
    mmproj_files = [f for f in gguf_files if "mmproj" in f.lower()]
    mmproj = next((f for f in mmproj_files if "q8_0" in f.lower()), None)
    if not mmproj:
        mmproj = next((f for f in mmproj_files if "f16" in f.lower()), None)
    if not mmproj and mmproj_files:
        mmproj = mmproj_files[0]

    return main_model, mmproj


def download_models() -> tuple[Path, Path | None]:
    """Download the main Q4_K_M GGUF and mmproj files into ./models/ if not already present."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    # Check if already downloaded locally
    existing_ggufs = list(MODELS_DIR.glob("*.gguf"))
    local_main = next(
        (p for p in existing_ggufs if "q4_k_m" in p.name.lower() and "mmproj" not in p.name.lower()),
        None,
    )
    local_mmproj = next((p for p in existing_ggufs if "mmproj" in p.name.lower()), None)

    if local_main and local_mmproj:
        print(f"[OK] Found existing model: {local_main.name}")
        print(f"[OK] Found existing mmproj: {local_mmproj.name}")
        return local_main, local_mmproj

    print(f"[INFO] Checking repository {REPO_ID}...")
    main_name, mmproj_name = find_target_files(REPO_ID)

    print(f"[DOWNLOAD] Main model: {main_name} (~5 GB)...")
    main_path = Path(
        hf_hub_download(
            repo_id=REPO_ID,
            filename=main_name,
            local_dir=str(MODELS_DIR),
        )
    )

    mmproj_path = None
    if mmproj_name:
        print(f"[DOWNLOAD] Vision projector (mmproj): {mmproj_name}...")
        mmproj_path = Path(
            hf_hub_download(
                repo_id=REPO_ID,
                filename=mmproj_name,
                local_dir=str(MODELS_DIR),
            )
        )
    else:
        print("[WARN] No mmproj file found; vision/image input will be disabled.")

    print("[DONE] Model download complete.")
    return main_path, mmproj_path


if __name__ == "__main__":
    try:
        download_models()
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)
